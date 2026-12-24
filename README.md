**End-to-End Data Quality Analytics Platform**

An end-to-end data quality and analytics platform designed to validate, clean, analyze, and monitor synthetic Salesforce CRM data through an automated data pipeline.

**Project Overview**

This project implements an automated workflow for processing Salesforce CRM data and identifying data quality issues such as missing values, duplicate records, inconsistent values, and anomalies.

It combines Python, SQL, PostgreSQL, Apache Airflow, Docker, and Power BI to transform raw CRM data into structured datasets, quality reports, and actionable business insights.

**Architecture**

The platform follows an end-to-end workflow:

1. **Data Generation:** Generate synthetic Salesforce CRM datasets.
2. **Data Validation:** Validate source data and database connectivity.
3. **Data Migration:** Load and organize data for downstream processing.
4. **Data Cleaning:** Handle missing values, duplicates, and inconsistencies.
5. **Data Quality Analysis:** Detect and report data quality issues.
6. **Data Analytics:** Calculate business KPIs and identify anomalies.
7. **Reporting:** Generate automated reports and dashboards.

**Database Design**

The project uses PostgreSQL to store migrated Salesforce data and support analytical workloads.

The database is organized into two layers:

* Staging Layer: Stores the 13 source Salesforce tables migrated from the SQLite database, using stg_ table prefixes.
* Data Warehouse Layer: Uses a dimensional model with fact and dimension tables, including:
    * fact_opportunity
    * dim_account
    * dim_campaign
    * dim_date

SQL scripts are provided to create the data warehouse schema and tables and run analytical queries.

**Technologies Used**

* **Python** – Data processing, cleaning, validation, and analytics.
* **SQL** – Database queries and analytical transformations.
* **PostgreSQL** – Relational database storage.
* **SQLite** – Synthetic source database.
* **Apache Airflow** – Workflow orchestration and scheduling.
* **Docker & Docker Compose** – Containerized environment.
* **Pandas & NumPy** – Data manipulation and analysis.
* **Power BI** – Interactive data visualization and reporting.
* **Git & GitHub** – Version control and project management.

**Dataset**

The project uses synthetic Salesforce CRM data containing 13 related tables:

Account, Lead, Contact, User, Opportunity, OpportunityContactRole, OpportunityHistory, Task, Event, Case, Campaign, CampaignMember, and Contract.

**Key Features**

* Automated end-to-end data pipeline.
* Data validation and database connectivity checks.
* Missing value and duplicate detection.
* Data cleaning and transformation.
* Referential integrity checks.
* Statistical analysis and anomaly detection.
* Business KPI generation.
* Automated quality reports.
* Interactive Power BI dashboard.

**Generated Reports**

The pipeline generates automated reports, including:

* Data cleaning and validation reports.
* Data quality issue summaries.
* Opportunity KPI reports.
* Monthly and yearly opportunity trends.
* Campaign and account performance reports.
* Anomaly detection summaries and detailed records.

Reports are saved under data/staging/ in organized output folders.

**Project Results**

The initial dataset analysis identified:

* 13 source tables.
* 26,296 original records.
* 12,325 missing values.
* 3 duplicate records removed during cleaning.
* 33 orphan references identified during data quality checks.
* 45 detected opportunity anomalies.

The pipeline generates detailed data quality and analytics reports.

**Dashboard**

The project includes an interactive Power BI dashboard built manually to visualize data quality metrics and business performance indicators.

Dashboard file: Data-Quality-Dashboard.pbix

**Getting Started**

**Prerequisites**

* Docker Desktop
* Git
* Python 3.12 or later
* PostgreSQL 16 (for the project database)

**1. Clone the Repository**

git clone https://github.com/Flwahaa/End-to-End-Data-Quality-Platform.git
cd End-to-End-Data-Quality-Platform

**2. Configure Environment Variables**

Copy the example environment file:

Windows (PowerShell):

Copy-Item .env.example .env

Linux/macOS:

cp .env.example .env

Open the .env file and update the database credentials and Airflow admin settings:

POSTGRES_USER=airflow
POSTGRES_PASSWORD=your_secure_password
AIRFLOW_ADMIN_USERNAME=admin
AIRFLOW_ADMIN_PASSWORD=your_admin_password
AIRFLOW_ADMIN_EMAIL=admin@example.com
DB_HOST=host.docker.internal
DB_PORT=5432
DB_NAME=data_quality_db
DB_USER=postgres
DB_PASSWORD=your_postgresql_password

Make sure PostgreSQL is running and the data_quality_db database exists before starting the pipeline.

Important: Never commit your .env file or expose database credentials on GitHub.

**3. Prepare the PostgreSQL Database**

Make sure PostgreSQL 16 is running.

Connect to the default postgres database and create the project database if it does not already exist:

CREATE DATABASE data_quality_db;

Next, connect to data_quality_db and execute the following SQL script to create the Data Warehouse schema and tables:

sql/create_warehouse.sql

The analytical queries are available in:

sql/analysis.sql

The project pipeline migrates Salesforce source tables into the PostgreSQL staging layer. The provided SQL scripts define the Data Warehouse tables and analytical queries.

**4. Start Docker Services**

Initialize Airflow:

docker compose up airflow-init

Start the services:

docker compose up -d

**5. Generate the Salesforce Dataset**

The dataset generator runs in a separate Python environment to avoid dependency conflicts with Apache Airflow.

Create and activate a virtual environment:

cd dataset_generator
python -m venv .venv

Windows:

.venv\Scripts\Activate.ps1

Linux/macOS:

source .venv/bin/activate

Install the generator:

pip install -e .

Generate the Salesforce dataset:

python main.py generate

The generated SQLite database and dataset files will be available in:

dataset_generator/outputs/latest/

The generated database is automatically accessible to Airflow through the Docker volume mount.

**6. Access Airflow**

Open:

http://localhost:8080

Log in using the Airflow admin credentials configured in .env.

Trigger the end_to_end_data_quality_pipeline DAG to execute the workflow.

**Repository Structure**

.
├── airflow/
│   └── dags/
├── dataset_generator/
├── sql/
├── src/
├── .env.example
├── .gitignore
├── docker-compose.yaml
├── requirements.txt
├── Data-Quality-Dashboard.pbix
└── README.md

**Author**

**Flwah**

GitHub: Flwahaa
