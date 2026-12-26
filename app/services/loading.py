import pandas as pd
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.logger import logger

def load_data(df: pd.DataFrame, db: Session):
    """
    Insert new employees and update existing employees.
    """

    required_columns = ['id', 'name', 'department', 'salary']

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )

    # Convert CSV id column into employee_id
    records = df.rename(
        columns={'id': 'employee_id'}
    ).to_dict(orient='records')

    inserted_count = 0
    updated_count = 0

    try:
        # Fetch existing employees from the database
        existing_employees = {
            employee.employee_id: employee
            for employee in db.query(Employee).all()
        }

        for record in records:

            employee_id = int(record['employee_id'])

            if employee_id in existing_employees:

                # Employee already exists: update the record
                employee = existing_employees[employee_id]

                employee.name = record['name']
                employee.department = record['department']
                employee.salary = record['salary']

                updated_count += 1

            else:

                # Employee does not exist: insert a new record
                employee = Employee(
                    employee_id=employee_id,
                    name=record['name'],
                    department=record['department'],
                    salary=record['salary']
                )

                db.add(employee)

                # Keep the map updated to avoid duplicate inserts
                # if the same ID appears again in this CSV.
                existing_employees[employee_id] = employee

                inserted_count += 1

        db.commit()

        logger.info("Inserted employees: %s", inserted_count)
        logger.info("Updated employees: %s", updated_count)

        return {
            "inserted": inserted_count,
            "updated": updated_count
        }

    except Exception:
        db.rollback()
        logger.exception("Error while loading employee records")
        raise