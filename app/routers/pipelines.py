import time
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db

from app.models.pipeline import Pipeline
from app.models.execution import Execution

from app.schemas.pipeline import PipelineCreate, PipelineResponse
from app.schemas.execution import ExecutionResponse

from app.services.extraction import extract_csv
from app.services.transformation import transform_data
from app.services.loading import load_data

from app.routers.files import UPLOAD_DIR
from app.logger import logger

router=APIRouter(
    prefix="/pipelines",
    tags=["Pipelines"]
)

@router.post("/", response_model=PipelineResponse)
def create_pipeline(pipeline: PipelineCreate, db: Session = Depends(get_db)):
    new_pipeline = Pipeline(
        name=pipeline.name,
        description=pipeline.description,
        source=pipeline.source
    )
    db.add(new_pipeline)
    db.commit()
    db.refresh(new_pipeline)

    return new_pipeline

@router.get("/", response_model=list[PipelineResponse])
def get_pipelines(db: Session = Depends(get_db)):
    pipelines = db.query(Pipeline).all()
    
    return pipelines

@router.put("/{pipeline_id}",response_model=PipelineResponse)
def update_pipeline(pipeline_id:int,pipeline:PipelineCreate,db:Session=Depends(get_db)):
	existing_pipeline=db.query(Pipeline).filter(Pipeline.id==pipeline_id).first()

	if existing_pipeline is None:
		raise HTTPException(
			status_code=404,
			detail="not found")
    
	existing_pipeline.name=pipeline.name
	existing_pipeline.description=pipeline.description
	existing_pipeline.source=pipeline.source

	db.commit()
	db.refresh(existing_pipeline)

	return existing_pipeline

@router.delete("/{pipeline_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_pipeline(pipeline_id:int,db:Session=Depends(get_db)):
	existing_pipeline=db.query(Pipeline).filter(Pipeline.id==pipeline_id).first()
	
	if existing_pipeline is None:
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="pipeline not found")
	
	db.delete(existing_pipeline)
	db.commit()
	
	return None

@router.get("/{pipeline_id}/executions",response_model=list[ExecutionResponse])
def get_pipeline_executions(pipeline_id: int,db: Session = Depends(get_db)):
    pipeline = db.query(Pipeline).filter(
        Pipeline.id == pipeline_id
    ).first()

    if pipeline is None:
        raise HTTPException(
            status_code=404,
            detail="Pipeline not found"
        )

    return pipeline.executions

@router.post("/{pipeline_id}/run", response_model=ExecutionResponse)
def run_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    logger.info("Pipeline execution started. Pipeline ID: %s", pipeline_id)
    
    pipeline=db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()

    if pipeline is None:
        raise HTTPException(status_code=404,detail="Pipeline not found")

    new_execution=Execution(
        pipeline_id=pipeline.id,
        status="running",
        records_processed=0,
        execution_time=None,
        error_message=None,
        extracted_records=0,
        transformed_records=0,
        loaded_records=0,
        inserted_records = 0,
        updated_records = 0
    )
    db.add(new_execution)
    db.commit()
    db.refresh(new_execution)

    execution_id=new_execution.id

    start_time=time.perf_counter()
    extracted_records=0
    transformed_records=0
    loaded_records=0
    inserted_records = 0
    updated_records = 0

    try:
        filename=pipeline.source
        if Path(filename).name != filename:
            raise ValueError("Invalid source filename")
        
        if Path(filename).suffix.lower() != ".csv":
            raise ValueError("Only CSV files are supported")
        
        file_path=UPLOAD_DIR / filename

        if not file_path.exists() or not file_path.is_file():
            raise FileNotFoundError("Source file not found")

        df=extract_csv(str(file_path))
        extracted_records=len(df)
        logger.info("Extracted records: %s", extracted_records)

        cleaned_df=transform_data(df)
        transformed_records=len(cleaned_df)
        logger.info("Transformed records: %s", transformed_records)

        # records_processed=load_data(cleaned_df,db)
        load_result = load_data(cleaned_df, db)

        inserted_records = load_result["inserted"]
        updated_records = load_result["updated"]

        loaded_records = inserted_records + updated_records
        logger.info("Loaded records: %s", loaded_records)

        execution_time=time.perf_counter()-start_time

        new_execution.status="success"
        new_execution.records_processed=loaded_records
        new_execution.execution_time=execution_time
        new_execution.error_message=None
        new_execution.extracted_records=extracted_records
        new_execution.transformed_records=transformed_records
        new_execution.loaded_records=loaded_records
        new_execution.inserted_records = inserted_records
        new_execution.updated_records = updated_records

        db.commit()
        db.refresh(new_execution)

        logger.info("Pipeline execution completed successfully. Pipeline ID: %s", pipeline_id)

        return new_execution

    except Exception as e:

        logger.exception("Pipeline execution failed. Pipeline ID: %s",pipeline_id)
        execution_time=time.perf_counter()-start_time

        db.rollback()

        failed_execution=db.query(Execution).filter(Execution.id==execution_id).first()
        if failed_execution is None:
            raise HTTPException(status_code=500,detail="Execution record not found after rollback.")
        
        failed_execution.status="failed"
        failed_execution.records_processed=loaded_records
        failed_execution.execution_time=execution_time
        failed_execution.error_message=str(e)
        failed_execution.extracted_records=extracted_records
        failed_execution.transformed_records=transformed_records
        failed_execution.loaded_records=loaded_records
        failed_execution.inserted_records = inserted_records
        failed_execution.updated_records = updated_records

        db.commit()
        db.refresh(failed_execution)

        return failed_execution

@router.get("/{pipeline_id}/stats")
def get_pipeline_stats(pipeline_id:int,db:Session=Depends(get_db)):
    pipeline=db.query(Pipeline).filter(Pipeline.id==pipeline_id).first()

    if pipeline is None:
        raise HTTPException(status_code=404,detail="Pipeline not found")

    total_executions=db.query(func.count(Execution.id)).filter(Execution.pipeline_id==pipeline_id).scalar()
    successful_executions=db.query(func.count(Execution.id)).filter(Execution.pipeline_id==pipeline_id,Execution.status=="success").scalar()
    failed_executions=db.query(func.count(Execution.id)).filter(Execution.pipeline_id==pipeline_id,Execution.status=="failed").scalar()
    total_records_loaded=db.query(func.coalesce(func.sum(Execution.loaded_records),0)).filter(Execution.pipeline_id==pipeline_id).scalar()

    return {
        "pipeline_id":pipeline_id,
        "pipeline_name":pipeline.name,
        "total_executions":total_executions,
        "successful_executions":successful_executions,
        "failed_executions":failed_executions,
        "total_records_loaded":total_records_loaded
    }