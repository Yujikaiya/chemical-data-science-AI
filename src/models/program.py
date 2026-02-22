from pydantic import BaseModel, Field


class Program(BaseModel):
    achievement_condition: str = Field(description="Conditions for Fulfilling Requirements")
    execution_plan: str = Field(description="Execution plan")
    code: str = Field(description="Code to be generated")
