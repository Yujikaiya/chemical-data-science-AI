"""Local subprocess-based sandbox implementing SandboxInterface."""

from __future__ import annotations

import base64
import glob
import io
import os
import re
import subprocess
import tempfile

from loguru import logger

from src.sandbox.interface import CodeExecutionResult


class LocalSandbox:
    """Executes Python code locally via subprocess in a temp directory.

    State is accumulated across run_code calls by prepending previous
    code snippets (mimicking E2B's persistent kernel).
    """

    # Candidate paths for sandbox Python, tried in order
    _PYTHON_CANDIDATES = [
        "/opt/sandbox-venv/bin/python",  # Docker image
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".venv", "bin", "python")),  # project venv
    ]

    def __init__(self, python_path: str | None = None) -> None:
        self._workdir = tempfile.mkdtemp(prefix="sandbox_")
        self._python = self._resolve_python(python_path)
        self._execution_count = 0
        self._path_map: dict[str, str] = {}
        self._previous_code: list[str] = []
        self._seen_pngs: set[str] = set()
        logger.info(f"LocalSandbox created: {self._workdir} (python={self._python})")

    @classmethod
    def _resolve_python(cls, explicit: str | None) -> str:
        """Find a usable Python with data-science packages."""
        # Explicit path or env var
        if explicit:
            return explicit
        env_val = os.environ.get("SANDBOX_PYTHON")
        if env_val and os.path.exists(env_val):
            return env_val
        # Try known candidate paths (don't resolve symlinks — venv needs its own path)
        for candidate in cls._PYTHON_CANDIDATES:
            if os.path.exists(candidate):
                return candidate
        # Last resort: system python
        return "python"

    def upload_file(self, remote_path: str, file_object: io.BytesIO) -> None:
        dest = os.path.join(self._workdir, os.path.basename(remote_path))
        file_object.seek(0)
        with open(dest, "wb") as f:
            f.write(file_object.read())
        self._path_map[remote_path] = dest

    def run_code(self, code: str, timeout: int = 1200) -> CodeExecutionResult:
        self._execution_count += 1
        # Rewrite remote paths to local paths
        for remote, local in self._path_map.items():
            code = code.replace(remote, local)

        processed_code = self._preprocess_code(code)

        # Build full script: accumulated state + new code
        # Suppress output from previous code by wrapping in contextlib
        preamble_parts = []
        for prev in self._previous_code:
            preamble_parts.append(prev)

        full_code = "\n".join(preamble_parts) + "\n" + processed_code if preamble_parts else processed_code

        script_path = os.path.join(self._workdir, f"script_{self._execution_count}.py")
        with open(script_path, "w") as f:
            f.write(full_code)

        env = os.environ.copy()
        env["MPLBACKEND"] = "Agg"
        # Ensure the sandbox Python's bin dir is on PATH (for pip subprocess calls)
        python_bin_dir = os.path.dirname(self._python)
        env["PATH"] = python_bin_dir + os.pathsep + env.get("PATH", "")

        try:
            result = subprocess.run(
                [self._python, script_path],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self._workdir,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return CodeExecutionResult(
                error=f"Execution timed out after {timeout}s",
                execution_count=self._execution_count,
            )
        except Exception as e:
            return CodeExecutionResult(
                error=str(e),
                execution_count=self._execution_count,
            )

        # Remember this code for state accumulation (only if successful)
        if result.returncode == 0:
            # Strip print statements from accumulated code to avoid duplicate output
            silent = self._silence_output(processed_code)
            self._previous_code.append(silent)

        # Collect only new PNG images (recursive — code may save to subdirs)
        results = []
        png_files = sorted(glob.glob(os.path.join(self._workdir, "**", "*.png"), recursive=True))
        for png_path in png_files:
            if png_path not in self._seen_pngs:
                self._seen_pngs.add(png_path)
                try:
                    with open(png_path, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode("utf-8")
                    results.append({"type": "png", "content": b64})
                except Exception:
                    logger.warning(f"Failed to read PNG: {png_path}")

        return CodeExecutionResult(
            stdout=result.stdout.strip(),
            stderr=result.stderr.strip(),
            error=result.stderr.strip() if result.returncode != 0 else None,
            results=results,
            execution_count=self._execution_count,
        )

    def close(self) -> None:
        import shutil
        try:
            shutil.rmtree(self._workdir, ignore_errors=True)
        except Exception:
            pass

    def _silence_output(self, code: str) -> str:
        """Remove print() calls and plt.show() from code to avoid duplicate output."""
        lines = []
        for line in code.split("\n"):
            stripped = line.strip()
            if stripped.startswith("print(") or stripped == "plt.show()":
                continue
            # Keep plt.savefig but skip the line (images already saved)
            if "plt.savefig(" in stripped:
                continue
            lines.append(line)
        return "\n".join(lines)

    def _preprocess_code(self, code: str) -> str:
        """Transform code for local execution."""
        lines = code.split("\n")
        processed = []
        savefig_counter = self._execution_count * 10  # avoid filename collisions

        for line in lines:
            # Convert !pip install / %pip install to subprocess call
            stripped = line.strip()
            if stripped.startswith(("!pip install", "%pip install", "!pip3 install")):
                # Extract package names after "install"
                pkgs = stripped.split("install", 1)[1].strip()
                if pkgs:
                    pkg_args = ", ".join(repr(p) for p in pkgs.split())
                    processed.append(
                        f"import subprocess; subprocess.run("
                        f"['{self._python}', '-m', 'pip', 'install', '-q', {pkg_args}]"
                        f")"
                    )
                continue

            # Insert savefig before plt.show()
            if re.match(r"\s*plt\.show\(\)", line):
                indent = line[: len(line) - len(line.lstrip())]
                savefig_counter += 1
                processed.append(
                    f"{indent}plt.savefig('figure_{savefig_counter}.png', dpi=150, bbox_inches='tight')"
                )

            processed.append(line)

        return "\n".join(processed)
