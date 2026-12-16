import sys
import tempfile
from pathlib import Path

# make "datamedic" importable even without `pip install -e .`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pandas as pd
import streamlit as st

from datamedic.analyzer import analyze
from datamedic.cleaner import clean_all
from datamedic.loader import load_data
from datamedic.profiler import profile
from datamedic.reporter import save_report
from datamedic.validator import validate

st.set_page_config(page_title="DataMedic", page_icon="🩺", layout="wide")


# ---------- helper functions ----------

def load_upload(uploaded):
    """Save the uploaded file to a temp file so load_data() can read it."""
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = tmp.name
    try:
        return load_data(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def show_profile(info):
    """Show rows / columns / duplicates and the per-column table."""
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", info["rows"])
    c2.metric("Columns", info["cols"])
    c3.metric("Duplicate rows", info["duplicates"])
    st.dataframe(pd.DataFrame(info["columns"]).T)


def build_report_html(before, after, log, analysis):
    """Create the HTML report in a temp folder and return its text."""
    with tempfile.TemporaryDirectory() as folder:
        path = save_report(before, after, log, analysis, out_dir=folder)
        return Path(path).read_text(encoding="utf-8")


# ---------- page ----------

st.title("🩺 DataMedic")
st.caption("Automatic data cleaning and analysis tool")

# sidebar: file upload + optional rule
with st.sidebar:
    st.header("1. Upload")
    uploaded = st.file_uploader("Choose a file", type=["csv", "xlsx", "xls", "json"])

    st.header("2. Validation (optional)")
    use_range = st.checkbox("Add a range check")
    range_col = st.text_input("Column name (cleaned, e.g. age)", value="age")
    low = st.number_input("Minimum", value=0.0)
    high = st.number_input("Maximum", value=120.0)

if uploaded is None:
    st.info("Upload a CSV, Excel or JSON file in the sidebar to begin.")
    st.stop()

try:
    df = load_upload(uploaded)
except Exception as error:
    st.error(f"Could not read the file: {error}")
    st.stop()

# raw data
st.subheader("Raw data")
st.dataframe(df.head(50))
before = profile(df)
show_profile(before)

# clean
if st.button("Clean my data", type="primary"):
    clean_df, log = clean_all(df)

    rules = {}
    if use_range:
        rules["ranges"] = {range_col.strip().lower(): (low, high)}

    st.session_state["result"] = {
        "file": uploaded.name,
        "clean_df": clean_df,
        "log": log,
        "issues": validate(clean_df, rules),
        "before": before,
        "after": profile(clean_df),
        "analysis": analyze(clean_df),
    }

result = st.session_state.get("result")

if result and result["file"] == uploaded.name:
    st.divider()
    st.header("Results")

    st.subheader("What was done")
    for line in result["log"]:
        st.write("✅", line)

    st.subheader("Validation")
    if result["issues"]:
        for issue in result["issues"]:
            st.warning(issue)
    else:
        st.success("No issues found")

    st.subheader("Cleaned data")
    st.dataframe(result["clean_df"])
    show_profile(result["after"])

    st.subheader("Analysis")
    analysis = result["analysis"]
    st.write("Summary statistics")
    st.dataframe(analysis["summary"])

    if analysis["correlation"] is not None:
        st.write("Correlation")
        st.dataframe(analysis["correlation"])

    if analysis["top_categories"]:
        with st.expander("Top values in text columns"):
            for col, counts in analysis["top_categories"].items():
                st.write(f"**{col}**")
                st.dataframe(
                    pd.Series(counts, name="count").to_frame()
                )

    # downloads
    st.subheader("Download")
    d1, d2 = st.columns(2)
    d1.download_button(
        "Cleaned data (CSV)",
        data=result["clean_df"].to_csv(index=False),
        file_name=Path(uploaded.name).stem + "_clean.csv",
        mime="text/csv",
    )
    d2.download_button(
        "Report (HTML)",
        data=build_report_html(
            result["before"], result["after"], result["log"], analysis
        ),
        file_name="datamedic_report.html",
        mime="text/html",
    )
