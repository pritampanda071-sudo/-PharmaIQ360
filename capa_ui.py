import streamlit as st
import pandas as pd
from database import connect
from datetime import date


def show_capa():

    st.header("CAPA Management Centre")

    st.caption(
        "Corrective and Preventive Action Management"
    )

    with connect() as conn:
        investigations = pd.read_sql_query(
            "SELECT * FROM investigations",
            conn
        )

    if investigations.empty:
        st.warning("No investigations available.")
        return

    st.subheader("Create CAPA Record")

    with st.form("capa_creation_form"):

        investigation_id = st.selectbox(
            "Select Investigation ID",
            investigations["id"].tolist()
        )

        corrective = st.text_area(
            "Corrective Action"
        )

        preventive = st.text_area(
            "Preventive Action"
        )

        responsible = st.text_input(
            "Responsible Person"
        )

        due_date = st.date_input(
            "Target Completion Date",
            min_value=date.today()
        )

        submitted = st.form_submit_button(
            "Create CAPA"
        )

    if submitted:

        if not all([
            corrective.strip(),
            preventive.strip(),
            responsible.strip()
        ]):
            st.error("Please complete all fields.")

        else:

            with connect() as conn:

                conn.execute(
                    """
                    INSERT INTO capa (
                        investigation_id,
                        corrective_action,
                        preventive_action,
                        responsible_person,
                        due_date,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        int(investigation_id),
                        corrective,
                        preventive,
                        responsible,
                        str(due_date),
                        "Open"
                    )
                )

                conn.commit()

            st.success(
                "CAPA record created successfully."
            )

    st.divider()

    st.subheader("CAPA History")

    with connect() as conn:

        records = pd.read_sql_query(
            "SELECT * FROM capa ORDER BY id DESC",
            conn
        )

    if records.empty:
        st.info("No CAPA records available.")

    else:

        col1, col2 = st.columns(2)

        col1.metric(
            "Total CAPA Records",
            len(records)
        )

        col2.metric(
            "Open CAPA Records",
            int((records["status"] == "Open").sum())
        )

        st.dataframe(
            records,
            use_container_width=True
        )

    st.info(
        "CAPA actions require investigation evidence "
        "and authorized QA review."
    )