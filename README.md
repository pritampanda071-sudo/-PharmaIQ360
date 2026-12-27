# PharmaIQ 360

### Integrated Pharmaceutical Quality & Compliance Intelligence Platform

Developed by Pritam Panda
M.Pharm (Pharmaceutical Chemistry), GNIPST

## Project Overview

PharmaIQ 360 is an independent educational software
prototype designed to demonstrate digital transformation
in pharmaceutical quality management and laboratory operations.

The platform combines pharmaceutical domain knowledge
with Python-based technology to demonstrate laboratory
data management, quality monitoring, risk assessment
and regulatory workflow concepts.

## Key Features

- Interactive Quality Management Dashboard
- Batch Registration and Monitoring
- Laboratory Information Management System (LIMS)
- Automated Out-of-Specification (OOS) Detection
- OOS Investigation Management
- Corrective and Preventive Action (CAPA) Tracking
- Quality Management System (QMS)
- Failure Mode and Effects Analysis (FMEA)
- Risk Priority Number (RPN) Calculation
- Audit Activity Logging
- Functional Testing Centre
- PDF and Excel Report Generation

## Technology Stack

- Python - Application Logic
- Streamlit - User Interface
- SQLite - Database Management
- SQL - Data Management
- Visual Studio Code - Development Environment

## System Architecture

User Interface
    |
Python Application Logic
    |
Quality and Risk Assessment Modules
    |
SQLite Database
    |
Dashboard and Quality Reports

## Pharmaceutical Quality Workflow

1. Register a pharmaceutical batch.
2. Enter laboratory quality control results.
3. Compare results against predefined specifications.
4. Identify out-of-specification results.
5. Initiate an OOS investigation.
6. Assess quality risks using FMEA.
7. Track corrective and preventive actions.
8. Review activity records and generate reports.

## Portfolio edition 2.1

[Live portfolio](https://pharmaiq360.onrender.com/)

The public portfolio defaults to a synthetic, session-isolated workspace. Choose the QC Analyst, QA Reviewer, or Admin demo role on the landing page; no public account setup or password is required. Each Streamlit browser session starts with sample batches, QC results, risk records, an investigation and a CAPA. Role switching preserves that session's changes; Reset sample workspace discards them. The database is temporary and must not be used for real or confidential data. Demo role selection is **not authentication**.

The previous local password-based workspace remains an explicit offline-only mode. Do not expose it to a public network. Render always uses the public demo.

## Running the Application

Install the required Python dependencies before running.

Start the application using:

```bash
python -m streamlit run app.py
```

By default the local run also opens the temporary demo. To run the private, password-based offline workspace, set `PHARMAIQ_LOCAL_MODE=1` and bind to loopback only:

```bash
PHARMAIQ_LOCAL_MODE=1 python -m streamlit run app.py --server.address=127.0.0.1
```

No real data should be entered in the public portfolio. Render free instances may sleep and discard local files, and no persistence or availability guarantee is made.

## Deployment

Use a Python Web Service on Render with these settings:

- Build: `pip install -r requirements.txt`
- Start: `streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true`
- Root directory: repository root
- Instance: Free, if offered for the account and use case
- Auto-deploy: on commit to main

## Functional checks

```bash
python -m unittest discover -s tests -v
```

The included tests cover configured QC limits, invalid numeric inputs, FMEA, access guards, batch holds, CAPA transitions, login, public workspace isolation, and Streamlit demo navigation. They do not constitute formal CSV/CSA, penetration testing, production security certification, or pharmaceutical method validation.

## Pharmaceutical Domain Concepts

- Good Manufacturing Practice (GMP)
- Quality Assurance (QA)
- Quality Control (QC)
- Laboratory Information Management System (LIMS)
- Quality Management System (QMS)
- Corrective and Preventive Action (CAPA)
- Computerized System Validation (CSV)
- Computer Software Assurance (CSA)
- Pharmaceutical Risk Management
- Data Integrity and ALCOA+ Principles

## Relevance to Life Sciences Consulting

This project demonstrates the application of
pharmaceutical domain knowledge and digital technology
to laboratory workflows, quality management, process
improvement and scientific data analysis.

## Development Approach

Developed as a self-initiated academic learning project
using AI-assisted coding, pharmaceutical workflow
design and functional testing.

## Project Limitations

PharmaIQ 360 is an educational proof of concept
using simulated pharmaceutical data.

It is not a commercially validated GxP system,
certified LIMS or regulatory-approved application.
It is not intended for actual pharmaceutical batch
release or regulated manufacturing decisions.

## Author

Pritam Panda
M.Pharm - Pharmaceutical Chemistry
Guru Nanak Institute of Pharmaceutical Science
and Technology (GNIPST)

Independent Technical Project | December 2026
## Application Screenshots

### 1. Quality Management Dashboard

![Dashboard](dashboard.jpg)

### 2. Laboratory Information Management System

![Smart LIMS](lims.jpg)

### 3. Out-of-Specification Investigation

![OOS Investigation](oos.jpg)

### 4. Corrective and Preventive Action Management

![CAPA Management](CAPA.jpg)
