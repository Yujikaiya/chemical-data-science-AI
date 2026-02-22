from pydantic import BaseModel, Field


# class Task(BaseModel):
#     hypothesis: str = Field(description="分析レポートにおいて検証可能な仮説")
#     purpose: str = Field(description="仮説の検証目的")
#     description: str = Field(description="具体的な分析方針と可視化対象")
#     chart_type: str = Field(description="グラフ想定, 例: ヒストグラム、棒グラフなど")


# class Plan(BaseModel):
#     purpose: str = Field(description="タスク要求から解釈される問い合わせ目的")
#     archivement: str = Field(description="タスク要求から推測されるタスク達成条件")
#     tasks: list[Task]


class Task(BaseModel):
    hypothesis: str = Field(
        title="hypothesis",
        description=(
            "Describe a testable hypothesis in detail, along with the reasoning behind it. "
            "Express the hypothesis concretely and clearly with respect to the causal relationships, trends, or expected outcomes to be tested via data analysis."
        ),
        examples=[
            "Because many people shop on weekends, sales increase on Saturdays and Sundays.",
            "Promotional initiatives for new users increase the first-purchase conversion rate.",
        ],
    )
    purpose: str = Field(
        title="purpose",
        description=(
            "Describe concretely the issues or objectives you aim to clarify by testing this hypothesis. "
            "Clearly indicate how validating the hypothesis would inform decision-making or operational improvement, or what insights you want to obtain."
        ),
        examples=[
            "Verify differences in sales by day of the week.",
            "Clarify, by target segment, how promotional initiatives change purchasing behavior.",
        ],
    )
    description: str = Field(
        title="description",
        description=(
            "Specify which analysis methods (e.g., univariate analysis, multivariate analysis, regression, "
            "clustering) will be used. Detail which variables will be used, specify function arguments and return values, and describe what comparisons and visualizations will be performed."
        ),
    )
    chart_type: str = Field(
        title="chart_type",
        description="Describe the type(s) of visualization you expect to use.",
        examples=[
            "Histogram",
            "Bar chart",
            "Line chart",
            "Pie chart",
            "Scatter plot",
        ],
    )


# class Plan(BaseModel):
#     purpose: str = Field(description="タスク要求から解釈される問い合わせ目的")
#     archivement: str = Field(description="タスク要求から推測されるタスク達成条件")
#     tasks: list[Task]


class Plan(BaseModel):
    purpose: str = Field(description="Inquiry objective interpreted from the task request")
    archivement: str = Field(description="Task completion criteria inferred from the task request")
    tasks: list[Task]


class SubTask(BaseModel):
    state: bool
    task: Task
