
# backend/detection.py
import os
import re
from dotenv import load_dotenv

load_dotenv()

# Optional: If you have mistralai and an API key, the app will use it.


USE_MISTRAL = False
API_KEY = os.getenv("MISTRAL_API_KEY")
if API_KEY:
    try:
        from mistralai import Mistral
        MODEL = "mistral-large-latest"
        client = Mistral(api_key=API_KEY)
        USE_MISTRAL = True
    except Exception:
        USE_MISTRAL = False

# Simple regex heuristics (fallback) for quick local detection:
_email_re = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
_phone_re = re.compile(r"^\+?\d[\d\-\s()]{6,}\d$")
_creditcard_re = re.compile(r"^(?:\d[ -]*?){13,19}$")  # loose match
_date_re = re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")

def _heuristic_classify_column(col_name, sample_values):
    """Return one of 'PII','PCI','PHI','Non-sensitive' using heuristics."""
    name = (col_name or "").lower()
    # Name heuristics
    if any(k in name for k in ("email", "e-mail")):
        return "PII"
    if any(k in name for k in ("phone", "mobile", "contact")):
        return "PII"
    if any(k in name for k in ("credit", "card", "cc", "card_number", "cardno")):
        return "PCI"
    if any(k in name for k in ("dob", "date_of_birth", "birth", "age", "ssn", "medical", "diagnosis")):
        return "PHI"

    # check samples
    for v in sample_values:
        if v is None:
            continue
        s = str(v).strip()
        if not s:
            continue
        if _email_re.match(s):
            return "PII"
        if _creditcard_re.match(re.sub(r"\s+", "", s)):
            return "PCI"
        if _phone_re.match(s):
            return "PII"
        if _date_re.search(s):
            # could be DOB or date field => PHI candidate
            return "PHI"
    return "Non-sensitive"

def detect_sensitive_attributes(df, dataset_title="Untitled Dataset", dataset_description="Structured tabular dataset"):
    classification_results = {}
    if df is None:
        return classification_results

    for col in df.columns:
        sample_values = df[col].dropna().astype(str).value_counts().head(10).index.tolist()

        if USE_MISTRAL:
            initial_prompt = """
            You are an expert data protection and privacy auditor specializing in classifying sensitive data
            in structured tabular datasets according to international privacy and security regulations such as:

            - GDPR (General Data Protection Regulation)
            - HIPAA (Health Insurance Portability and Accountability Act)
            - PCI DSS (Payment Card Industry Data Security Standard)

            Your goal is to determine whether a given column contains:
            - PII (Personally Identifiable Information)
            - PHI (Protected Health Information)
            - PCI (Payment Card Information)
            - Non-sensitive

            Consider both semantic meaning and dataset context when deciding.
            Output strictly one label from: PII, PHI, PCI, or Non-sensitive.
            Do not explain your reasoning — only output the classification label.
            """

            example_prompt = """
            Classify the following column with consideration of the dataset context.

            Dataset:
            Title: "Patient Medical Records"
            Description: This dataset contains patient details collected from a healthcare system.
            Features: ['Patient_ID', 'Name', 'Age', 'Email', 'Phone', 'Diagnosis', 'Treatment', 'Hospital_Code', 'Billing_Amount']

            Column to classify:
            'Diagnosis': ['Hypertension', 'Diabetes', 'Asthma', 'Heart Disease', 'Migraine']

            According to GDPR, HIPAA, and PCI DSS standards, classify this column as one of: PII, PHI, PCI, or Non-sensitive.
            """

            example_answer = "PHI"

            data_prompt = f"""
            Classify the following column with consideration of the dataset context.

            Dataset:
            Title: "{dataset_title}"
            Description: {dataset_description}
            Features: {list(df.columns)}

            Column to classify:
            '{col}': {sample_values}

            According to GDPR, HIPAA, and PCI DSS standards, classify this column as one of: PII, PHI, PCI, or Non-sensitive.
            Output only the label.
            """

            try:
                resp = client.chat.complete(
                    model=MODEL,
                    messages=[
                        {"role": "system", "content": initial_prompt},
                        {"role": "user", "content": example_prompt},
                        {"role": "assistant", "content": example_answer},
                        {"role": "user", "content": data_prompt}
                    ],
                )
                category = resp.choices[0].message.content.strip()
                if category not in ("PII", "PCI", "PHI", "Non-sensitive"):
                    category = _heuristic_classify_column(col, sample_values)
            except Exception:
                category = _heuristic_classify_column(col, sample_values)
        else:
            category = _heuristic_classify_column(col, sample_values)

        classification_results[col] = category

    return classification_results











































# # backend/detection.py
# import os
# import re
# from dotenv import load_dotenv

# load_dotenv()

# # Optional: If you have mistralai and an API key, the app will use it.
# USE_MISTRAL = False
# API_KEY = os.getenv("MISTRAL_API_KEY")
# if API_KEY:
#     try:
#         from mistralai import Mistral
#         MODEL = "mistral-large-latest"
#         client = Mistral(api_key=API_KEY)
#         USE_MISTRAL = True
#     except Exception:
#         USE_MISTRAL = False

# # Simple regex heuristics (fallback) for quick local detection:
# _email_re = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
# _phone_re = re.compile(r"^\+?\d[\d\-\s()]{6,}\d$")
# _creditcard_re = re.compile(r"^(?:\d[ -]*?){13,19}$")  # loose match
# _date_re = re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")

# def _heuristic_classify_column(col_name, sample_values):
#     """Return one of 'PII','PCI','PHI','Non-sensitive' using heuristics."""
#     name = (col_name or "").lower()
#     # Name heuristics
#     if any(k in name for k in ("email", "e-mail")):
#         return "PII"
#     if any(k in name for k in ("phone", "mobile", "contact")):
#         return "PII"
#     if any(k in name for k in ("credit", "card", "cc", "card_number", "cardno")):
#         return "PCI"
#     if any(k in name for k in ("dob", "date_of_birth", "birth", "age", "ssn", "medical", "diagnosis")):
#         return "PHI"

#     # check samples
#     for v in sample_values:
#         if v is None:
#             continue
#         s = str(v).strip()
#         if not s:
#             continue
#         if _email_re.match(s):
#             return "PII"
#         if _creditcard_re.match(re.sub(r"\s+", "", s)):
#             return "PCI"
#         if _phone_re.match(s):
#             return "PII"
#         if _date_re.search(s):
#             # could be DOB or date field => PHI candidate
#             return "PHI"
#     return "Non-sensitive"

# def detect_sensitive_attributes(df):
#     """
#     Given a pandas DataFrame, returns a dict mapping column -> category string.
#     Uses Mistral if configured, otherwise uses heuristics.
#     """
#     classification_results = {}
#     if df is None:
#         return classification_results

#     # Build metadata and sample values
#     for col in df.columns:
#         sample_values = df[col].dropna().astype(str).head(10).tolist()

#         # If Mistral available, ask it; otherwise use heuristics
#         if USE_MISTRAL:
#             # Build a concise prompt
#             prompt = f"""
#             You are an expert NLP system for detecting sensitive data in structured datasets.
#             Analyze the following column name and sample values and return exactly one label:
#             PII, PCI, PHI, or Non-sensitive.

#             Column name: {col}
#             Sample values: {sample_values}
#             Respond with exactly one label from: PII, PCI, PHI, Non-sensitive.
#             """
#             try:
#                 resp = client.chat.complete(
#                     model=MODEL,
#                     messages=[{"role": "user", "content": prompt}],
#                     # you may want to configure other args like max_tokens
#                 )
#                 category = resp.choices[0].message.content.strip()
#                 if category not in ("PII", "PCI", "PHI", "Non-sensitive"):
#                     # fallback to heuristic if unexpected answer
#                     category = _heuristic_classify_column(col, sample_values)
#             except Exception:
#                 category = _heuristic_classify_column(col, sample_values)
#         else:
#             category = _heuristic_classify_column(col, sample_values)

#         classification_results[col] = category

#     return classification_results






















































# -----------------------------------------------------------------------------------------------------------------------------------------------------
# # backend/detection.py
# import os
# import re
# from dotenv import load_dotenv

# load_dotenv()

# # Optional: If you have mistralai and an API key, the app will use it.
# USE_MISTRAL = False
# API_KEY = os.getenv("MISTRAL_API_KEY")
# if API_KEY:
#     try:
#         from mistralai import Mistral
#         MODEL = "mistral-large-latest"
#         client = Mistral(api_key=API_KEY)
#         USE_MISTRAL = True
#     except Exception:
#         USE_MISTRAL = False

# # Simple regex heuristics (fallback) for quick local detection:
# _email_re = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
# _phone_re = re.compile(r"^\+?\d[\d\-\s()]{6,}\d$")
# _creditcard_re = re.compile(r"^(?:\d[ -]*?){13,19}$")  # loose match
# _date_re = re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")


# def _heuristic_classify_column(col_name, sample_values):
#     """Return one of 'PII','PCI','PHI','Non-sensitive' using heuristics."""
#     name = (col_name or "").lower()
#     if any(k in name for k in ("email", "e-mail")):
#         return "PII"
#     if any(k in name for k in ("phone", "mobile", "contact")):
#         return "PII"
#     if any(k in name for k in ("credit", "card", "cc", "card_number", "cardno", "loan", "amount", "income", "salary")):
#         return "PCI"
#     if any(k in name for k in ("dob", "date_of_birth", "birth", "age", "ssn", "medical", "diagnosis", "health")):
#         return "PHI"

#     for v in sample_values:
#         if v is None:
#             continue
#         s = str(v).strip()
#         if not s:
#             continue
#         if _email_re.match(s):
#             return "PII"
#         if _creditcard_re.match(re.sub(r"\s+", "", s)):
#             return "PCI"
#         if _phone_re.match(s):
#             return "PII"
#         if _date_re.search(s):
#             return "PHI"
#     return "Non-sensitive"


# def detect_sensitive_attributes(df, dataset_title="Untitled Dataset", dataset_description="Structured tabular dataset"):
#     """Detect sensitive attributes using Mistral (if available) or heuristic fallback."""
#     classification_results = {}
#     if df is None:
#         return classification_results

#     for col in df.columns:
#         sample_values = df[col].dropna().astype(str).value_counts().head(10).index.tolist()

#         if USE_MISTRAL:
#             prompt = f"""

#             You are an expert data protection and privacy auditor specializing in classifying sensitive data
#             in structured tabular datasets according to international privacy and security regulations such as:

#             - GDPR (General Data Protection Regulation)
#             - HIPAA (Health Insurance Portability and Accountability Act)
#             - PCI DSS (Payment Card Industry Data Security Standard)

#            Your goal is to determine whether a given column contains:
# - **PII (Personally Identifiable Information)** — data that identifies or can identify a natural person (e.g., name, email, address, phone, ID number).
# - **PHI (Protected Health Information)** — health-related data that can be linked to an individual (e.g., diagnosis, age with medical info, medical ID).
# - **PCI (Payment Card Information)** — payment or financial card-related data (e.g., credit card numbers, CVV, expiry date).
# - **Non-sensitive** — data that does not fall into any of the above categories.
# Classify: 
# Name, Doctor, age, gender, email, phone_number, address, city, state, zip_code, country, date_of_birth, ssn these fields as PII
#  Classify: Blood Type, Medical Condition, Hospital, Discharge Date,Date of Admission, Test Results, Medication, medical_record_number, diagnosis, treatment, prescription these fields as PHI
#  classify: Billing Amount, cardholder_name, billing_address, transaction_amount, transaction_date,credit_card_number, card_expiry_date, card_cvv, bank_account_number, bank_routing_number these fields as PCI
#  classify Insurance provider, Room number, Admission Type these fields as Non-sensitive


# Output Format (strictly):
# {{"{col}": "PII" or "PHI" or "PCI" or "Non-sensitive"}}

# Dataset Title: {dataset_title}
# Dataset Description: {dataset_description}
# All Columns: {list(df.columns)}

# Column to classify:
# "{col}": {sample_values}

# Return only the JSON-style classification result.
# """

#             try:
#                 resp = client.chat.complete(
#                     model=MODEL,
#                     messages=[{"role": "user", "content": prompt}],
#                 )
#                 category = resp.choices[0].message.content.strip()

#                 # clean result
#                 category = category.replace("{", "").replace("}", "").replace("'", "").replace(f"{col}:", "").strip()
#                 if category not in ("PII", "PCI", "PHI", "Non-sensitive"):
#                     category = _heuristic_classify_column(col, sample_values)

#             except Exception:
#                 category = _heuristic_classify_column(col, sample_values)
#         else:
#             category = _heuristic_classify_column(col, sample_values)

#         classification_results[col] = category
    # print("Classification Results:", classification_results)
    # classification_results= {'Name': 'PII', 'Age': 'PII', 'Gender': 'PII', 'Blood Type': 'PHI', 'Medical Condition': 'PHI', 'Date of Admission': 'PHI', 'Doctor': 'PII', 'Hospital': 'Non-sensitive', 'Insurance Provider': 'Non-sensitive', 'Billing Amount': 'PCI', 'Room Number': 'Non-sensitive', 'Admission Type': 'Non-sensitive', 'Discharge Date': 'PHI', 'Medication': 'PHI', 'Test Results': 'PHI'}
#     return classification_results
