# backend/masking.py
import re
import pandas as pd

def anonymize_column(series: pd.Series):
    """Mask data while preserving structure (replace alnum with * but preserve separators)."""
    def mask_value(x):
        s = str(x)
        # replace alphanumeric characters with '*', keep punctuation
        return re.sub(r"[A-Za-z0-9]", "*", s)
    return series.astype(str).apply(mask_value)

def mask_sensitive_data(df, categories, selected_columns=None):
    """
    df: pandas DataFrame
    categories: dict with keys 'PII','PHI','PCI' mapping to list of columns
    selected_columns: optional list of columns to mask (overrides categories)
    """
    if df is None:
        return None

    df_masked = df.copy(deep=True)

    # determine columns to mask
    to_mask = set()
    if selected_columns:
        to_mask.update(selected_columns)
    else:
        for cat in ["PII", "PHI", "PCI"]:
            to_mask.update(categories.get(cat, []))

    for col in list(to_mask):
        if col in df_masked.columns:
            try:
                df_masked[col] = anonymize_column(df_masked[col])
            except Exception:
                # fallback: convert to str then mask
                df_masked[col] = df_masked[col].astype(str).apply(lambda x: re.sub(r"[A-Za-z0-9]", "*", str(x)))
    return df_masked
