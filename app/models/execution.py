from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.database import base

class Execution(base):
    __tablename__ = "executions"

    id=Column(Integer,primary_key=True,index=True)
    pipeline_id=Column(Integer,ForeignKey("pipelines.id"),nullable=False)
    status=Column(String(50),nullable=False)
    records_processed = Column(Integer, default=0)
    execution_time = Column(Float, nullable=True)
    error_message = Column(Text, nullable=True)
    extracted_records = Column(Integer, default=0)
    transformed_records = Column(Integer, default=0)
    loaded_records = Column(Integer, default=0)
    inserted_records = Column(Integer, default=0)
    updated_records = Column(Integer, default=0)

    pipeline=relationship("Pipeline",back_populates="executions")