import pandas as pd
from pathlib import Path
from app.logger import logger

def extract_csv(file_path: str):
    """
    Extracts data from a CSV file and returns it as a pandas DataFrame.

    Args:
        file_path (str): The path to the CSV file.

    Returns:
        pd.DataFrame: The extracted data as a pandas DataFrame.
    """
    logger.info("Starting CSV extraction: %s", file_path)

    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"The file '{file_path}' does not exist or is not a valid file.")

    # Check file extension
    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported")

    try:
        df = pd.read_csv(path)
        logger.info("CSV extraction completed. Records: %s", len(df))

    except pd.errors.EmptyDataError:
        logger.error("CSV file is empty: %s",file_path)
        raise ValueError("CSV file is empty")

    except pd.errors.ParserError:
        raise ValueError("Invalid CSV format")

    # Check whether CSV contains records
    if df.empty:
        raise ValueError("CSV file contains no records")

    # Check required columns
    required_columns = ["id", "name", "department", "salary"]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing_columns))}"
        )

    return df
