from __future__ import annotations

import io
from typing import TYPE_CHECKING, Union

if TYPE_CHECKING:
    from e2b_code_interpreter import Sandbox
    from src.sandbox.interface import SandboxInterface


def set_dataframe(
    sandbox: Union[Sandbox, SandboxInterface],
    file_object: io.BytesIO,
    timeout: int = 1200,
    remote_data_path: str = "/home/data.csv",
) -> object:
    if hasattr(sandbox, "files"):
        # E2B Sandbox native
        sandbox.files.write(remote_data_path, file_object)
    else:
        # SandboxInterface
        sandbox.upload_file(remote_data_path, file_object)
    return sandbox.run_code(
        f"import pandas as pd; df = pd.read_csv('{remote_data_path}')",
        timeout=timeout,
    )
