from fastapi import APIRouter,UploadFile, File, HTTPException, Depends
from pathlib import Path
import uuid
from app.services.extraction import extract_csv
from app.services.transformation import transform_data
from app.services.loading import load_data
from sqlalchemy.orm import Session
from app.database import get_db

router = APIRouter(
    prefix="/files",
    tags=["files"]
)

UPLOAD_DIR=Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload")
def upload_file(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower()!=".csv":
        raise HTTPException(status_code=400, detail="Invalid file type. Only CSV files are allowed.")

    stored_filename = f"{uuid.uuid4().hex}.csv"
    file_path = UPLOAD_DIR / stored_filename

    total_size=0

    try:
        with file_path.open("wb") as buffer:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break

                total_size+=len(chunk)

                if total_size>10*1024*1024:
                    raise HTTPException(status_code=413, detail="File size exceeds the maximum limit of 10MB.")

                buffer.write(chunk)
    except Exception:
        file_path.unlink(missing_ok=True)
        raise

    return {
        "message": "File uploaded successfully.",
        "original_filename": Path(file.filename).name,
        "stored_filename": stored_filename,
        "file_size": total_size
    }

@router.get("/")
def get_uploaded_files():
    uploaded_files = []

    for file_path in UPLOAD_DIR.iterdir():
        if file_path.is_file() and file_path.suffix.lower() == ".csv":
            uploaded_files.append({
                "filename": file_path.name,
                "file_size": file_path.stat().st_size
            }
            )

    return {
        "total_uploaded_files": len(uploaded_files),
        "uploaded_files": uploaded_files
    }

@router.delete("/{filename}")
def delete_uploaded_file(filename: str):
    file_path = UPLOAD_DIR / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found.")

    file_path.unlink()

    return {
        "message": "File deleted successfully.",
        "deleted_filename": filename
    }

@router.get("/{filename}/preview")
def preview_csv(filename:str):

    file_path = UPLOAD_DIR / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404,detail="File not found.")

    try:
        df=extract_csv(str(file_path))
        records=df.head(10).fillna("").to_dict(orient="records")

        return {
            "filename": filename,
            "total_records": len(df),
            "columns": df.columns.tolist(),
            "preview_records": records
        }

    except Exception as e:
        raise HTTPException(status_code=400,detail=f"Error reading CSV file: {str(e)}")

@router.get("/{filename}/cleaned-preview")
def preview_cleaned_csv(filename:str):

    file_path = UPLOAD_DIR / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404,detail="File not found.")

    try:
        df=extract_csv(str(file_path))
        original_rows=len(df)
        cleaned_df=transform_data(df)
        records=cleaned_df.head(10).to_dict(orient="records")

        return {
            "filename": filename,
            "original_records": original_rows,
            "total_records": len(cleaned_df),
            "columns": cleaned_df.columns.tolist(),
            "preview_records": records
        }

    except Exception as e:
        raise HTTPException(status_code=400,detail=f"Error processing CSV file: {str(e)}")

@router.post("/{filename}/load")
def load_csv_to_mysql(filename:str, db:Session=Depends(get_db)):
    file_path = UPLOAD_DIR / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404,detail="File not found.")

    try:
        df=extract_csv(str(file_path))
        cleaned_df=transform_data(df)
        records_loaded=load_data(cleaned_df,db)

        return {
            "message": "Data loaded successfully into the database.",
            "filename": filename,
            "records_loaded": records_loaded
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400,detail=f"Error loading data: {str(e)}")