
from pydantic import BaseModel, Field, field_validator


# Used when creating a pipeline
class PipelineCreate(BaseModel):

    name: str = Field(min_length=3, max_length=50)

    description: str | None = Field(
        default=None,
        max_length=200
    )

    source: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("Pipeline name cannot contain only spaces")

        return value

    @field_validator("source")
    @classmethod
    def validate_source(cls, value):
        if not value.lower().endswith(".csv"):
            raise ValueError("Source must end with .csv")

        return value


# Used when returning pipeline information
class PipelineResponse(BaseModel):

    id: int
    name: str
    description: str | None = None
    source: str

    model_config = {"from_attributes": True}
