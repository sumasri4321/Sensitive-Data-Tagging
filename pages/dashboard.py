# pages/dashboard.py
import streamlit as st
import pandas as pd

from backend.ingestion import read_and_validate
from backend.detection import detect_sensitive_attributes
from backend.categorization import categorize_data
from backend.masking import mask_sensitive_data

def process_uploaded_file(uploaded_file):
    """Reads and validates uploaded file into a dataframe (or raises)."""
    if uploaded_file is None:
        return None
    df = read_and_validate(uploaded_file)
    return df

def show():
    st.success("✅ You are logged in as DB Admin")
    st.write("---")
    st.title("Admin Dashboard")

    # Initialize session_state keys
    if "uploaded_df" not in st.session_state:
        st.session_state.uploaded_df = None
    if "sensitive_info" not in st.session_state:
        st.session_state.sensitive_info = {}
    if "categories" not in st.session_state:
        st.session_state.categories = {}
    if "masked_df" not in st.session_state:
        st.session_state.masked_df = None

    # Layout: two columns
    left_col, right_col = st.columns([1, 1], gap="large")

    # LEFT: Upload & Preview
    with left_col:
        st.subheader("Upload & Preview")
        uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"], key="uploader")
        if uploaded_file is not None:
            try:
                df = process_uploaded_file(uploaded_file)
                st.session_state.uploaded_df = df
                st.success(f"Loaded file: {uploaded_file.name} ({df.shape[0]} rows, {df.shape[1]} cols)")
                st.markdown("**Preview:**")
                st.dataframe(df.head(10), use_container_width=True)
            except Exception as e:
                st.error(f"Failed to read file: {e}")
                st.session_state.uploaded_df = None

        st.write("")  # spacing
        # Approve Sensitive Data Tagging button
        if st.button("Approve Sensitive Data Tagging", disabled=st.session_state.uploaded_df is None):
            # Run detection -> categorization
            with st.spinner("Detecting sensitive attributes..."):
                df_for_detect = st.session_state.uploaded_df
                try:
                    sensitive_info = detect_sensitive_attributes(df_for_detect)
                    categories = categorize_data(sensitive_info)
                    st.session_state.sensitive_info = sensitive_info
                    st.session_state.categories = categories
                    st.success("Sensitive data tagging completed.")
                except Exception as e:
                    st.error(f"Error during detection/categorization: {e}")

    # RIGHT: Detected categories and masking options
    with right_col:
        st.subheader("Results & Masking")
        if not st.session_state.sensitive_info:
            st.info("No detection results yet. After upload, click 'Approve Sensitive Data Tagging' to run detection.")
        else:
            # Display detected categories in a neat table
            categories = st.session_state.categories or {}
            # prepare a dataframe for nice display: each row category + comma-joined attrs
            rows = []
            for cat, cols in categories.items():
                if cols:
                    rows.append({"Category": cat, "Attributes": ", ".join(cols)})
            if rows:
                cat_df = pd.DataFrame(rows)
                st.markdown("**Detected Categories**")
                st.table(cat_df)
            else:
                st.write("No sensitive attributes detected.")

            st.write("---")
            # Masking choices
            st.markdown("### Masking Sensitive Attributes")
            # All sensitive columns list
            all_sensitive_columns = []
            for key in ("PII", "PHI", "PCI"):
                all_sensitive_columns.extend(categories.get(key, []))
            all_sensitive_columns = list(dict.fromkeys(all_sensitive_columns))  # unique preserving order

            if not all_sensitive_columns:
                st.info("No sensitive attributes to mask.")
            else:
                mask_all = st.checkbox("Mask all detected sensitive attributes", value=False)

                selected = []
                if mask_all:
                    selected = all_sensitive_columns
                else:
                    # let user pick specific attributes via multiselect or checkboxes
                    # show categories as grouped checkboxes
                    selected = []
                    for cat in ("PII", "PHI", "PCI"):
                        cols = categories.get(cat, [])
                        if not cols:
                            continue
                        st.markdown(f"**{cat}**")
                        # use checkbox per column for clarity
                        cols_selected = []
                        for c in cols:
                            key = f"mask_{cat}_{c}"
                            checked = st.checkbox(f"{c}", key=key)
                            if checked:
                                cols_selected.append(c)
                        selected.extend(cols_selected)

                apply_mask = st.button("Apply Masking", disabled=(len(selected) == 0))
                if apply_mask:
                    with st.spinner("Applying mask..."):
                        try:
                            df_masked = mask_sensitive_data(st.session_state.uploaded_df, categories, selected_columns=selected)
                            st.session_state.masked_df = df_masked
                            st.success("Masking applied.")
                        except Exception as e:
                            st.error(f"Masking failed: {e}")

            # Show masked preview (if exists)
            if st.session_state.masked_df is not None:
                st.markdown("**Masked Data Preview**")
                st.dataframe(st.session_state.masked_df.head(10), use_container_width=True)

            # Download button in right bottom
            st.write("")  # spacer
            # Keep download button at the end
            if st.session_state.masked_df is not None:
                csv_bytes = st.session_state.masked_df.to_csv(index=False).encode("utf-8")
                st.download_button("Download Masked Data", csv_bytes, file_name="masked_data.csv", mime="text/csv")
            else:
                st.info("Apply masking to enable downloading masked data.")
