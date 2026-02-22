from src.llms.apis import openai
from src.llms.models import LLMResponse
from src.llms.utils import load_template
from src.models import DataThread, Program


def generate_code(
    data_info: str,
    user_request: str,
    remote_save_dir: str = "outputs/process_id/id",
    previous_thread: DataThread | None = None,
    model: str = "gpt-4o-mini-2024-07-18",
    template_file: str = "src/prompts/generate_code.jinja",
    sandbox_backend: str = "e2b",
) -> LLMResponse:
    template = load_template(template_file)
    system_message = template.render(
        data_info=data_info,
        remote_save_dir=remote_save_dir,
        sandbox_backend=sandbox_backend,
    )
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"task requirements: {user_request}"},
    ]
    # 自己修正：レビュー結果（5.4.3項参照）があれば反映する
    if previous_thread:
        # 前のスレッドのコードを追加
        messages.append({"role": "assistant", "content": previous_thread.code})
        # 前のスレッドの標準出力と標準エラーを追加
        if previous_thread.stdout and previous_thread.stderr:
            messages.extend(
                [
                    {"role": "system", "content": f"stdout: {previous_thread.stdout}"},
                    {"role": "system", "content": f"stderr: {previous_thread.stderr}"},
                ],
            )
        # 前のスレッドの観測結果を追加
        if previous_thread.observation:
            messages.append(
                {
                    "role": "user",
                    "content": f"Please regenerate the code to meet user requirements, using the following as a reference: {previous_thread.observation}",
                },
            )
    return openai.generate_response(
        messages,
        model=model,
        response_format=Program,
    )
