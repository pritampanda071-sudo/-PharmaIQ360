import streamlit as st
import pandas as pd
from database import connect
from qms import calculate_risk
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def read_table(table):
    c = connect()
    try:
        return pd.read_sql_query(
            f"SELECT * FROM {table}", c
        )
    finally:
        c.close()


def show_risk():
    st.header("Risk Assessment Centre")
    st.caption("Failure Mode and Effects Analysis (FMEA)")

    batches = read_table("batches")

    if batches.empty:
        st.warning("Register a batch first.")
        return

    with st.form("risk_form"):
        batch = st.selectbox(
            "Batch ID", batches["batch_id"].tolist()
        )
        user = st.text_input("Assessor Name")
        hazard = st.text_area("Hazard / Failure Mode")

        severity = st.slider("Severity", 1, 5, 3)
        occurrence = st.slider("Occurrence", 1, 5, 3)
        detection = st.slider("Detectability difficulty", 1, 5, 3)

        submit = st.form_submit_button("Calculate and Save Risk")

    if submit:
        if not hazard.strip() or not user.strip():
            st.error("Enter assessor name and hazard.")
        else:
            rpn, level = calculate_risk(
                severity, occurrence, detection
            )

            c = connect()
            try:
                c.execute("""
                    INSERT INTO risk_assessments
                    (batch_id, hazard, severity, occurrence,
                     detectability, rpn, risk_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    batch, hazard, severity, occurrence,
                    detection, rpn, level
                ))

                c.execute("""
                    INSERT INTO audit_trail
                    (user_name, action, details)
                    VALUES (?, ?, ?)
                """, (
                    user,
                    "Risk Assessment Created",
                    f"Batch {batch}: RPN {rpn}, {level}"
                ))
                c.commit()
            finally:
                c.close()

            st.metric("Risk Priority Number", rpn)

            if level.lower() == "high":
                st.error(f"Risk Level: {level}")
            else:
                st.info(f"Risk Level: {level}")

    st.subheader("Risk Assessment History")
    st.dataframe(
        read_table("risk_assessments"),
        use_container_width=True
    )


def show_audit():
    st.header("Audit Trail Centre")
    st.caption("Electronic activity and record tracking")

    df = read_table("audit_trail")

    st.metric("Recorded Activities", len(df))

    search = st.text_input("Search Activity")

    if search and not df.empty:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(
                search, case=False, regex=False
            )
        ).any(axis=1)
        df = df[mask]

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "Download Activity Log",
        df.to_csv(index=False).encode("utf-8"),
        "audit_trail.csv",
        "text/csv"
    )

    st.info(
        "Prototype activity log. Not a validated "
        "21 CFR Part 11 audit trail."
    )


def show_validation():
    st.header("Computerized System Validation Centre")
    st.caption("Risk-based functional verification")

    st.write("CSV / CSA Demonstration")

    if st.button("Execute Functional Tests"):
        results = []

        def check(test_id, name, expected, function):
            try:
                actual = function()
                status = "PASS" if actual == expected else "FAIL"
            except Exception as e:
                actual = str(e)
                status = "FAIL"

            results.append({
                "Test ID": test_id,
                "Test Case": name,
                "Expected": str(expected),
                "Actual": str(actual),
                "Status": status
            })

        check(
            "TC-001", "Database connectivity", 1,
            lambda: database_test()
        )

        check(
            "TC-002", "High risk calculation", 80,
            lambda: calculate_risk(5, 4, 4)[0]
        )

        check(
            "TC-003", "Minimum RPN", 1,
            lambda: calculate_risk(1, 1, 1)[0]
        )

        check(
            "TC-004", "Maximum RPN", 125,
            lambda: calculate_risk(5, 5, 5)[0]
        )

        check(
            "TC-005", "High risk classification", "High",
            lambda: calculate_risk(5, 4, 4)[1]
        )

        check(
            "TC-006", "CAPA table accessibility", True,
            lambda: isinstance(read_table("capa"), pd.DataFrame)
        )

        check(
            "TC-007", "Audit table accessibility", True,
            lambda: isinstance(
                read_table("audit_trail"), pd.DataFrame
            )
        )

        st.session_state["validation_results"] = results

    if "validation_results" in st.session_state:
        df = pd.DataFrame(
            st.session_state["validation_results"]
        )

        a, b, c = st.columns(3)
        a.metric("Total Tests", len(df))
        b.metric("Passed", int((df["Status"] == "PASS").sum()))
        c.metric("Failed", int((df["Status"] == "FAIL").sum()))

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Validation Results",
            df.to_csv(index=False).encode("utf-8"),
            "validation_results.csv",
            "text/csv"
        )

    st.warning(
        "Educational functional testing only. "
        "Formal validation requires approved protocols, "
        "documented evidence and QA approval."
    )


def database_test():
    c = connect()
    try:
        return c.execute("SELECT 1").fetchone()[0]
    finally:
        c.close()


def show_reports():
    st.header("Quality Reporting Centre")
    st.caption("Integrated pharmaceutical quality reporting")

    c = connect()
    try:
        tables = [
            row[0] for row in c.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        ]
    finally:
        c.close()

    data = {
        table: read_table(table)
        for table in tables
    }

    summary = pd.DataFrame([
        {"Module": name, "Total Records": len(df)}
        for name, df in data.items()
    ])

    st.subheader("Quality Management Summary")
    st.dataframe(summary, use_container_width=True)

    if not summary.empty:
        st.bar_chart(
            summary.set_index("Module")["Total Records"]
        )

    excel = BytesIO()

    with pd.ExcelWriter(excel, engine="openpyxl") as writer:
        summary.to_excel(
            writer, sheet_name="Summary", index=False
        )
        for name, df in data.items():
            df.to_excel(
                writer, sheet_name=name[:31], index=False
            )

    st.download_button(
        "Download Complete Excel Report",
        excel.getvalue(),
        "PharmaIQ360_Quality_Report.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    pdf = BytesIO()
    styles = getSampleStyleSheet()

    story = [
        Paragraph("PharmaIQ 360", styles["Title"]),
        Paragraph(
            "Integrated Quality Management Report",
            styles["Heading2"]
        ),
        Paragraph(
            "Prepared by: Pritam Panda | M.Pharm",
            styles["Normal"]
        ),
        Spacer(1, 20)
    ]

    for name, df in data.items():
        story.append(Paragraph(
            f"{name.replace('_', ' ').title()}: "
            f"{len(df)} records",
            styles["Normal"]
        ))
        story.append(Spacer(1, 8))

    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Educational prototype. Simulated data only. "
        "Not a batch release certificate.",
        styles["Normal"]
    ))

    SimpleDocTemplate(pdf).build(story)

    st.download_button(
        "Download PDF Summary Report",
        pdf.getvalue(),
        "PharmaIQ360_Quality_Summary.pdf",
        "application/pdf"
    )
