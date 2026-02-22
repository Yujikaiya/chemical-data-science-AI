from src.llms.apis import openai
from src.llms.models import LLMResponse
from src.llms.utils import load_template
from src.models import DataThread, Review


def generate_review(
    data_info: str,
    user_request: str,
    data_thread: DataThread,
    has_results: bool = False,
    remote_save_dir: str = "outputs/process_id/id",
    model: str = "gpt-4o-mini-2024-07-18",
    template_file: str = "src/prompts/generate_review.jinja",
) -> LLMResponse:
    template = load_template(template_file)
    system_instruction = template.render(
        data_info=data_info,
        remote_save_dir=remote_save_dir,
    )
    # Describe execution results as text (structured output doesn't support images)
    results_description = ""
    if has_results:
        result_parts = []
        for res in data_thread.results:
            if res["type"] == "png":
                result_parts.append("[PNG image was generated successfully]")
            else:
                result_parts.append(f"Result: {res.get('content', '')}")
        results_description = "\n".join(result_parts)
    messages = [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": user_request},
        {"role": "assistant", "content": data_thread.code},
        *(
            [{"role": "system", "content": f"execution results:\n{results_description}"}]
            if results_description
            else []
        ),
        {"role": "system", "content": f"stdout: {data_thread.stdout}"},
        {"role": "system", "content": f"stderr: {data_thread.stderr}"},
        *(
            [{"role": "system", "content": f"error traceback: {data_thread.error}"}]
            if data_thread.error
            else []
        ),
        {
            "role": "user",
            "content": "Please provide feedback on the execution results.",
        },
    ]
    return openai.generate_response(
        messages,
        model=model,
        response_format=Review,
    )
