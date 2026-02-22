import io

from loguru import logger

from src.modules import describe_dataframe, generate_plan


def main() -> None:
    data_path = "data/assym_screening.csv"
    template_file = "src/prompts/generate_plan.jinja"
    user_request = "To maximize ee, perform data analysis using the results of the catalyst ligand screening and conduct chemical considerations"

    with open(data_path, "rb") as fi:
        file_object = io.BytesIO(fi.read())
    data_info = describe_dataframe(file_object=file_object, template_file=template_file)

    response = generate_plan(
        data_info=data_info,
        user_request=user_request,
        model="o3-mini-2025-01-31",
    )
    plan = response.content
    logger.info(plan.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
