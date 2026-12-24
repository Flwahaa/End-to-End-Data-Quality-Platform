**End-to-End Data Quality Analytics Platform**

An end-to-end data quality and analytics platform designed to validate, clean, analyze, and monitor synthetic Salesforce CRM data through an automated data pipeline.

**Project Overview**

This project implements an automated workflow for processing Salesforce CRM data and identifying data quality issues such as missing values, duplicate records, orphan references, and inconsistent records.

It combines Python, SQL, PostgreSQL, Apache Airflow, Docker, and Power BI to transform raw CRM data into structured datasets, data quality reports, and actionable business insights.

**Architecture**

The platform follows an end-to-end workflow:

1. **Data Generation:** Generate synthetic Salesforce CRM datasets.
2. **Data Validation:** Validate source database availability, table existence, and PostgreSQL connectivity.
3. **Data Migration:** Migrate the 13 source tables from SQLite into PostgreSQL staging tables.
4. **Data Cleaning:** Remove exact duplicate records, identify missing values, and detect referential integrity issues.
5. **Data Quality Analysis:** Perform data quality checks and generate reports on detected issues.
6. **Data Analytics:** Calculate business KPIs, analyze trends and performance, and perform rule-based anomaly detection.
7. **Reporting:** Generate automated data quality and analytics reports.

**Database Design**

The project uses PostgreSQL to store migrated Salesforce data and support data processing and analytical workloads.

The database design includes two layers:

* **Staging Layer:** Stores the 13 source Salesforce tables migrated from SQLite, using stg_ table prefixes.
* **Data Warehouse Layer:** Includes a dimensional model with fact and dimension tables, such as:
    * fact_opportunity
    * dim_account
    * dim_campaign
    * dim_date

SQL scripts are provided to create the Data Warehouse schema and tables and execute analytical queries.

The staging layer is used by the automated pipeline, while the provided SQL scripts define the Data Warehouse structure and analytical queries.

**Technologies Used**

* **Python** – Data processing, cleaning, validation, and analytics.
* **SQL** – Database queries and analytical transformations.
* **PostgreSQL** – Relational database storage.
* **SQLite** – Synthetic source database.
* **Apache Airflow** – Workflow orchestration and task management.
* **Docker & Docker Compose** – Containerized environment and service management.
* **Pandas & NumPy** – Data manipulation and analysis.
* **Power BI** – Interactive data visualization and reporting.
* **Git & GitHub** – Version control and project management.

**Dataset**

The project uses synthetic Salesforce CRM data containing 13 related tables:

Account, Lead, Contact, User, Opportunity, OpportunityContactRole, OpportunityHistory, Task, Event, Case, Campaign, CampaignMember, and Contract.

**Key Features**

* Automated end-to-end data pipeline.
* Source database and connectivity validation.
* Missing value and duplicate detection.
* Exact duplicate removal.
* Referential integrity checks and orphan reference detection.
* CampaignMember business rule validation.
* Business KPI generation and performance analysis.
* Rule-based anomaly detection.
* Automated data quality and analytics reports.
* Interactive Power BI dashboard.

**Generated Reports**

The pipeline generates automated reports, including:

* Data cleaning and validation reports.
* Data quality issue summaries.
* Opportunity KPI reports.
* Monthly and yearly opportunity trends.
* Campaign and account performance reports.
* Anomaly detection summaries and detailed records.

Reports are saved under data/staging/ in organized output folders, with timestamped folders for analytics reports.

**Project Results**

The initial dataset analysis identified:

* **13** source tables.
* **26,296** original records.
* **12,325** missing values.
* **3** duplicate records removed during cleaning.
* **33** orphan references identified during data quality checks.
* **45** detected opportunity anomalies.

The detected anomalies represent approximately 5.76% of the 781 opportunities, based on a predefined opportunity amount threshold.

The pipeline generates detailed data quality and analytics reports to support data monitoring and business analysis.

**Dashboard**

The project includes an interactive Power BI dashboard built manually to visualize data quality metrics and business performance indicators.

Dashboard file: Data-Quality-Dashboard.pbix

**Getting Started**

**Prerequisites**

* Docker Desktop
* Git
* Python 3.12 or later (for dataset generation)
* PostgreSQL 16 (for the project database)

**1. Clone the Repository**

git clone https://github.com/Flwahaa/End-to-End-Data-Quality-Platform.git
cd End-to-End-Data-Quality-Platform

**2. Configure Environment Variables**

Copy the example environment file.

**Windows (PowerShell):**

Copy-Item .env.example .env

**Linux/macOS:**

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

Make sure the PostgreSQL service hosting data_quality_db is running and the project database exists before starting the pipeline.

**Important:** Never commit your .env file or expose database credentials on GitHub.

**3. Prepare the PostgreSQL Database**

Make sure PostgreSQL 16 is running on the host machine and accessible from Docker.

Connect to PostgreSQL and create the project database if it does not already exist:

CREATE DATABASE data_quality_db;

Next, connect to data_quality_db and execute the SQL script provided in:

sql/create_werehouse.sql

The analytical queries are available in:

sql/analysis.sql

The project pipeline migrates the Salesforce source tables into the PostgreSQL staging layer. The provided SQL scripts define the Data Warehouse tables and analytical queries.

**4. Start Docker Services**

Initialize Airflow:

docker compose up airflow-init

After initialization completes successfully, start the services:

docker compose up -d

**5. Generate the Salesforce Dataset**

The dataset generator runs in a separate Python environment to avoid dependency conflicts with Apache Airflow.

Create and activate a virtual environment:

cd dataset_generator
python -m venv .venv

**Windows:**

.venv\Scripts\Activate.ps1

**Linux/macOS:**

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
│   ├── dags/
│   ├── logs/
│   └── plugins/
├── dashboards/
├── data/
├── dataset_generator/
├── docs/
├── notebooks/
├── sql/
├── src/
├── .env.example
├── .gitignore
├── docker-compose.yaml
├── requirements.txt
└── Data-Quality-Dashboard.pbix

**Author**

**Flwah**

GitHub: Flwahaa
