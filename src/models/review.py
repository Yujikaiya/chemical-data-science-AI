from pydantic import BaseModel, Field


# class Review(BaseModel):
#     observation: str = Field(description="コードに対するフィードバックやコメント")
#     is_completed: bool = Field(description="実行結果がタスク要求を満たすか")


class Review(BaseModel):
    observation: str = Field(
        title="Objective interpretation of execution results",
        description=(
            "First, record objective facts about the code's execution results. "
            'For example: "Completed successfully and obtained result XX." or "An error occurred." '
            "Then evaluate whether the execution results satisfy at least the minimum requirements provided by the user. "
            "If the requirements are not met, add the policy/plan for corrections."
        ),
    )
    is_completed: bool = Field(
        title="Task completion conditions",
        description=(
            "Evaluate whether the execution results meet the user's minimum requirements. "
            "Set to False if the task requirements are not met; set to True if the minimum requirements are satisfied, even if there are points for improvement."
        ),
    )
