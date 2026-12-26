from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.execution import Execution
from app.models.pipeline import Pipeline
from app.schemas.execution import ExecutionCreate,ExecutionResponse

router = APIRouter(
    prefix="/executions",
    tags=["executions"]
)

@router.post("/", response_model=ExecutionResponse)
def create_execution(execution: ExecutionCreate, db: Session = Depends(get_db)):
    """
    Create a new execution.
    """
    pipeline = db.query(Pipeline).filter(Pipeline.id == execution.pipeline_id).first()
    if pipeline is None:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    new_execution = Execution(
        pipeline_id=execution.pipeline_id,
        status=execution.status,
        records_processed=execution.records_processed,
        execution_time=execution.execution_time,
        error_message=execution.error_message
    )
    db.add(new_execution)
    db.commit()
    db.refresh(new_execution)
    return new_execution

@router.get("/",response_model=list[ExecutionResponse])
def get_all_executions(db: Session = Depends(get_db)):
    """
    Retrieve all executions.
    """
    executions = db.query(Execution).all()
    return executions

@router.get("/{execution_id}", response_model=ExecutionResponse)
def get_execution(execution_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific execution by ID.
    """
    execution = db.query(Execution).filter(Execution.id == execution_id).first()
    if execution is None:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution

