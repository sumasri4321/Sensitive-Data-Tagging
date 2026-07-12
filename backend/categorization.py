# backend/categorization.py

def categorize_data(sensitive_info):
    """
    sensitive_info: dict column -> category string (PII/PHI/PCI/Non-sensitive)
    Returns categories dict: {"PII":[cols], "PHI":[...], "PCI":[...], "Non-sensitive":[...]}
    """
    categories = {"PII": [], "PHI": [], "PCI": [], "Non-sensitive": []}
    for col, cat in sensitive_info.items():
        if cat not in categories:
            # guard against unknown labels
            categories.setdefault(cat, []).append(col)
        else:
            categories[cat].append(col)
    return categories
