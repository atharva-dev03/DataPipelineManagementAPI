import pandas as pd
from app.logger import logger

def transform_data(df:pd.DataFrame):
    """
    Transforms the input DataFrame by performing data cleaning.

    Args:
        df (pd.DataFrame): The input DataFrame to be transformed.

    Returns:
        pd.DataFrame: The transformed DataFrame.
    """
    logger.info("Starting employee data transformation")

    df=df.copy()

    required_columns = ["id", "name", "department", "salary"]
    missing_columns = set(required_columns) - set(df.columns)
    if missing_columns:
        raise ValueError(f"The following required columns are missing from the DataFrame: {', '.join(missing_columns)}")

    #1. Remove duplicate rows
    df = df.drop_duplicates()

    # 2. Remove rows with missing required values
    df = df.dropna(subset=required_columns)

    # 3. Remove extra spaces from text columns
    for column in ["name", "department"]:
        df[column] = df[column].str.strip()

    # 4. Standardize department names
    df["department"] = df["department"].str.upper()

    # 5. Convert columns to numeric values
    df["id"] = pd.to_numeric(df["id"], errors="coerce")
    df["salary"] = pd.to_numeric(df["salary"], errors="coerce")

    # Remove rows where numeric conversion failed
    df = df.dropna(subset=["id", "salary"])

    # Employee IDs must be positive integers
    valid_ids = (
        (df["id"] > 0) &
        (df["id"] % 1 == 0)
    )
    
    df = df[valid_ids]
    
    # Convert ID to integer
    df["id"] = df["id"].astype(int)

    # Salary must be non-negative
    df = df[df["salary"] >= 0]

    # Name and department cannot be empty
    df = df[
        (df["name"] != "") &
        (df["department"] != "")
    ]

    logger.info("Transformation completed. Valid records: %s",len(df))

    return df