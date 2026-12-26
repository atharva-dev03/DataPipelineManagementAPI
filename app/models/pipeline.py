from sqlalchemy import Column, Integer, String, Text
from app.database import base
from sqlalchemy.orm import relationship

class Pipeline(base):
    __tablename__="pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    source = Column(String(255), nullable=False)

    executions = relationship("Execution", back_populates="pipeline", cascade="all, delete-orphan")