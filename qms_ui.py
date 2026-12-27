import streamlit as st
import pandas as pd
from database import connect
from qms import calculate_risk


def show_oos():

    st.header("OOS Investigation Centre")

    with connect() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM qc_results WHERE status = 'OOS'",
            conn
        )

    if df.empty:
        st.success("No OOS results found.")
        return

    st.warning("OOS results require investigation.")
    st.dataframe(df)

    with st.form("oos_form"):

        result_id = st.selectbox(
            "Select OOS Result ID",
            df["id"].tolist()
        )

        investigator = st.text_input(
            "Investigator Name"
        )

        observation = st.text_area(
            "Initial Investigation Observation"
        )

        submitted = st.form_submit_button(
            "Create Investigation"
        )

        if submitted:

            if not investigator.strip() or not observation.strip():
                st.error("Complete all fields.")
                return

            batch_id = df.loc[
                df["id"] == result_id,
                "batch_id"
            ].iloc[0]

            with connect() as conn:

                existing = conn.execute(
                    "SELECT id FROM investigations WHERE qc_result_id = ?",
                    (int(result_id),)
                ).fetchone()

                if existing:
                    st.warning("Investigation already exists.")
                    return

                conn.execute("""
                    INSERT INTO investigations
                    (qc_result_id, batch_id,
                     investigator, observation)
                    VALUES (?, ?, ?, ?)
                """, (
                    int(result_id),
                    batch_id,
                    investigator,
                    observation
                ))

                conn.execute("""
                    INSERT INTO audit_trail
                    (user_name, action, details)
                    VALUES (?, ?, ?)
                """, (
                    investigator,
                    "OOS Investigation Created",
                    f"Batch: {batch_id}, Result: {result_id}"
                ))

            st.success("Investigation created successfully.")

    st.subheader("Investigation History")

    with connect() as conn:
        history = pd.read_sql_query(
            "SELECT * FROM investigations",
            conn
        )

    st.dataframe(history)
    