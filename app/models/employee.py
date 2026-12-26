from sqlalchemy import Column, Integer, String, Float
from app.database import base

class Employee(base):
    __tablename__ = 'employee_records'

    id=Column(Integer, primary_key=True, index=True)
    employee_id=Column(Integer,nullable=False)
    name=Column(String(255),nullable=False)
    department=Column(String(255),nullable=False)
    salary=Column(Float,nullable=False)