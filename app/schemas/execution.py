from pydantic import BaseModel,Field
from typing import Optional
from enum import Enum

class ExecutionStatus(str, Enum):
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"

class ExecutionCreate(BaseModel):
    """
    Schema for creating an execution.
    """
    pipeline_id: int
    status: ExecutionStatus
    records_processed: int = Field(default=0, ge=0)
    execution_time: Optional[float] = Field(default=None,ge=0)
    error_message: Optional[str] = None


class ExecutionResponse(BaseModel):
    """
    Schema for returning execution details.
    """
    id: int
    pipeline_id: int
    status: ExecutionStatus
    records_processed: int
    execution_time: Optional[float] = None
    error_message: Optional[str] = None
    extracted_records: int
    transformed_records: int
    loaded_records: int
    inserted_records: int
    updated_records: int

    model_config = {
        "from_attributes": True,
    }