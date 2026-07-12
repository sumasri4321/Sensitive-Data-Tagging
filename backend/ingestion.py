# backend/ingestion.py
import pandas as pd

def read_and_validate(uploaded_file):
    """
    Accept a Streamlit UploadedFile (or a path string). Return a DataFrame.
    Raises ValueError on unsupported/empty files.
    """
    if uploaded_file is None:
        return None

    # If uploaded_file is a streamlit UploadedFile, it behaves like a file-like object
    filename = getattr(uploaded_file, "name", None)
    if filename:
        lower = filename.lower()
        try:
            if lower.endswith(".csv"):
                # pandas can read file-like objects
                df = pd.read_csv(uploaded_file, low_memory=False)
            elif lower.endswith(".xlsx") or lower.endswith(".xls"):
                df = pd.read_excel(uploaded_file, engine="openpyxl")
            else:
                raise ValueError("Unsupported file type: " + filename)
        except Exception as e:
            # re-raise with clearer message
            raise ValueError(f"Error while reading {filename}: {e}") from e
    else:
        # If uploaded_file is already a path string
        if isinstance(uploaded_file, str):
            if uploaded_file.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file, low_memory=False)
            elif uploaded_file.lower().endswith((".xlsx", ".xls")):
                df = pd.read_excel(uploaded_file, engine="openpyxl")
            else:
                raise ValueError("Unsupported file path type")
        else:
            raise ValueError("Unable to determine uploaded file type")

    # Validate
    if df is None or df.empty:
        raise ValueError("Uploaded file is empty or unreadable")

    # Optional: basic cleaning/trimming of column names
    df.columns = [str(c).strip() for c in df.columns]
    return df
