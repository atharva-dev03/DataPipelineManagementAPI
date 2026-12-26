from fastapi import FastAPI,HTTPException
# from pydantic import BaseModel,Field,field_validator
from app.database import engine, base
from sqlalchemy import text
from app.models.pipeline import Pipeline
from app.models.execution import Execution
from app.models.employee import Employee
from app.routers.pipelines import router as pipeline_router
from app.routers.execution import router as execution_router
from app.routers.files import router as files_router

app=FastAPI()

app.include_router(pipeline_router)
app.include_router(execution_router)
app.include_router(files_router)

base.metadata.create_all(bind=engine)

@app.get("/test-db")
def test_db():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
    return {"message": "Database connection successful"}

@app.get("/")
def home():
    return {"message": "Data Pipeline API is running!"}
# app = FastAPI(
#     title="Data Pipeline API",
#     description="This API allows you to manage and monitor data pipelines.",
#     version="1.0.0",
# )

# pipelines = [
#     {
#         "id": 1,
#         "name": "Pipeline A",
#         "status": "active",
#     }
# ]

# class PipelineCreate(BaseModel):
#     name:str = Field(
#         min_length=3,
#         max_length=50,
#     )
#     description: str | None = Field(
#         default=None,
#         max_length=200,
#     )
#     source: str = Field(
#         min_length=3,
#         max_length=100,
#     )
#     destination: str = Field(
#         min_length=3,
#         max_length=100,
#     )
#     @field_validator("name")
#     @classmethod
#     def validate_name(cls,value):
#         if not value.strip():
#             raise ValueError("Pipeline name cannot be empty")
#         return value.strip()
    
#     @field_validator("source")
#     @classmethod
#     def validate_source(cls,value):
#         if not value.endswith(".csv"):
#             raise ValueError("Only CSV files are supported as source")
#         return value

# class PipelineResponse(BaseModel):
#     id:int
#     name:str
#     description:str | None
#     source:str
#     destination:str
#     status:str


# #retrieve all pipelines
# @app.get("/pipelines",response_model=list[PipelineResponse])
# def get_pipelines():
#     return pipelines

# #retrieve a specific pipeline by id
# @app.get("/pipelines/{pipeline_id}",response_model=PipelineResponse)
# def get_pipeline(pipeline_id:int):
#     for pipeline in pipelines:
#         if pipeline["id"] == pipeline_id:
#             return pipeline
        
#     raise HTTPException(
#         status_code=404,
#         detail = "pipeline not found "
#     )

# #create a pipeline
# @app.post("/pipelines",response_model=PipelineResponse)
# def create_pipeline(pipeline:PipelineCreate):
#     new_pipeline={
#         "id":len(pipelines)+1,
#         **pipeline.model_dump(),
#         "status":"active"
#     }
#     pipelines.append(new_pipeline)

#     return new_pipeline

# #delete a pipeline
# @app.delete("/pipelines/{pipeline_id}")
# def delete_pipeline(pipeline_id:int):
#     for pipeline in pipelines:
#         if pipeline["id"] == pipeline_id:
#             pipelines.remove(pipeline)
#             return {"message":"pipeline deleted successfully"}
        
#     raise HTTPException(
#         status_code=404,
#         detail = "pipeline not found"
#     )