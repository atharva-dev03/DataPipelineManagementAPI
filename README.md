# Data Pipeline Management API

A backend application built using **Python, FastAPI, MySQL, and Pandas** to automate employee data processing through an ETL (Extract, Transform, Load) pipeline.

## Project Overview

The Data Pipeline Management API allows users to upload employee CSV files, clean and transform employee data, and load the processed records into a MySQL database.

It also provides pipeline execution tracking, execution history, error handling, and logging.

## Technologies Used

- **Python** – Backend programming
- **FastAPI** – REST API development
- **MySQL** – Relational database
- **SQLAlchemy** – Database ORM
- **Pandas** – CSV processing and data transformation
- **Pydantic** – Data validation
- **Uvicorn** – ASGI server
- **Postman / Swagger UI** – API testing

## Features

### 1. CSV File Management
- Upload CSV files.
- View uploaded CSV files.
- Delete uploaded CSV files.

### 2. Data Extraction
- Read CSV files using Pandas.
- Validate file existence and CSV format.
- Check required columns.

### 3. Data Transformation
- Remove duplicate rows.
- Handle missing values.
- Remove invalid employee records.
- Clean text fields and standardize department names.
- Validate employee IDs and salaries.

### 4. Data Loading
- Insert new employee records into MySQL.
- Update existing employee records using upsert logic.
- Prevent duplicate employee records.

### 5. Pipeline Management
- Create and manage pipelines.
- Execute data pipelines.
- Track extraction, transformation, and loading results.

### 6. Execution Monitoring
- Track pipeline execution status.
- Store execution history.
- Monitor extracted, transformed, inserted, updated, and loaded records.
- Calculate execution time.

### 7. Error Handling and Logging
- Validate CSV files and employee data.
- Handle pipeline execution failures.
- Store error messages in execution history.
- Record application events and errors in log files.

## Project Structure

```text
DataPipelineManagementAPI/
│
├── app/
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   ├── services/
│   ├── main.py
│   ├── database.py
│   └── logger.py
│
├── uploads/
├── logs/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Environment variables, uploaded CSV files, logs, and virtual environment files are excluded from Git.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/DataPipelineManagementAPI.git
cd DataPipelineManagementAPI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root and configure your MySQL connection details.

Use the variable names expected by your application's database configuration.

Never commit your `.env` file.

### 6. Create the MySQL database

Create the database in MySQL Workbench and configure the connection using your `.env` settings.

Run your application's required database table creation and schema setup steps.

### 7. Start the FastAPI server

```bash
uvicorn app.main:app --reload
```

## API Documentation

After starting the server, open:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

Use these interfaces to explore and test the available API endpoints.

## Learning Outcomes

Through this project, I gained practical experience in:

- Developing REST APIs using FastAPI.
- Working with MySQL and SQLAlchemy.
- Processing CSV files using Pandas.
- Implementing ETL workflows.
- Validating and cleaning real-world data.
- Implementing database insert and update operations.
- Managing pipeline execution history.
- Handling exceptions and application logging.

## Future Improvements

- Background pipeline execution.
- Pipeline scheduling.
- Advanced execution monitoring.
- Improved transaction management.
- Automated testing.

---

**Project:** Data Pipeline Management API  
**Built with:** Python, FastAPI, MySQL, Pandas, and SQLAlchemy