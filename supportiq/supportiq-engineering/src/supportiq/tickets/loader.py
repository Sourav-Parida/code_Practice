import pandas as pd
from .errors import SchemaError
import logging

logger = logging.getLogger(__name__)
REQUIRED_COLUMNS = {"ticket_id", "customer_id", "description", "created_at", "status"}

def load_tickets(path : str) -> pd.DataFrame:
    logger.info(f"Loading tickets from {path}")
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        logger.error(f"File not found: {path}")
        raise
    except pd.errors.EmptyDataError:
        logger.error(f"No data: {path} is empty")
        raise
    
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    # validate schema
    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        logger.error(f"Missing required columns: {sorted(missing_columns)}")
        raise SchemaError(f"Missing required columns: {sorted(missing_columns)}")
    logger.info(f"Successfully loaded tickets from {path} with shape {df.shape}")
    return df