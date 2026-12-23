import os
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, URL

# 1. LOAD ENVIRONMENT VARIABLES

project_path = Path(__file__).resolve().parent.parent
load_dotenv(project_path / ".env")

password = os.getenv("DB_PASSWORD")

if not password:
    raise ValueError("Database password is missing in .env")

# 2. DATABASE CONNECTION

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER", "postgres"),
    password=password,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "data_quality_db")
)

engine = create_engine(database_url)

try:

    # 3. LOAD ALL TABLES

    inspector = inspect(engine)
    tables = inspector.get_table_names(schema="public")

    data = {}

    for table in tables:
        data[table] = pd.read_sql_table(
            table, engine, schema="public"
        )

    print("=" * 55)
    print("AUTOMATED DATA QUALITY REPORT")
    print("=" * 55)

    total_rows = 0
    total_missing = 0
    total_duplicates = 0

    # 4. DATA QUALITY CHECKS

    for table, df in data.items():

        print(f"\nTABLE: {table}")
        print("-" * 45)

        rows = len(df)
        total_rows += rows
        print("Total Rows:", rows)

        missing = int(df.isnull().sum().sum())
        total_missing += missing
        print("Total Missing Values:", missing)

        missing_columns = df.isnull().sum()
        missing_columns = missing_columns[missing_columns > 0]

        if not missing_columns.empty:
            print("\nColumns with Missing Values:")
            print(missing_columns)

        duplicates = int(df.duplicated().sum())
        total_duplicates += duplicates
        print("\nDuplicate Rows:", duplicates)

        if table == "campaignmember" and duplicates > 0:

            duplicate_records = df[df.duplicated(keep=False)]

            print("\nDuplicate Records:")
            print(duplicate_records.to_string(index=False))

        if "Id" in df.columns:

            duplicate_ids = int(df["Id"].duplicated().sum())
            print("Duplicate IDs:", duplicate_ids)

        if table == "campaignmember":

            both_missing = df[
                df["LeadId"].isna() &
                df["ContactId"].isna()
            ]

            both_filled = df[
                df["LeadId"].notna() &
                df["ContactId"].notna()
            ]

            print("\nCAMPAIGN MEMBER VALIDATION")
            print("Both IDs Missing:", len(both_missing))
            print("Both IDs Filled:", len(both_filled))
            print(
                "Exactly One ID Filled:",
                len(df) - len(both_missing) - len(both_filled)
            )
            # 5. REFERENTIAL INTEGRITY CHECKS

    foreign_key_checks = {
        "account": [
            ("ParentId", "account")
        ],
        "contact": [
            ("AccountId", "account"),
            ("ReportsToId", "contact")
        ],
        "lead": [
            ("ConvertedAccountId", "account"),
            ("ConvertedContactId", "contact"),
            ("ConvertedOpportunityId", "opportunity")
        ],
        "opportunity": [
            ("AccountId", "account"),
            ("CampaignId", "campaign")
        ],
        "opportunitycontactrole": [
            ("OpportunityId", "opportunity"),
            ("ContactId", "contact")
        ],
        "opportunityhistory": [
            ("OpportunityId", "opportunity")
        ],
        "case": [
            ("AccountId", "account"),
            ("ContactId", "contact")
        ],
        "campaignmember": [
            ("CampaignId", "campaign"),
            ("LeadId", "lead"),
            ("ContactId", "contact")
        ],
        "contract": [
            ("AccountId", "account")
        ]
    }

    total_orphans = 0

    print("\n" + "=" * 55)
    print("REFERENTIAL INTEGRITY REPORT")
    print("=" * 55)

    for table, checks in foreign_key_checks.items():

        if table not in data:
            continue

        df = data[table]

        for column, reference_table in checks:

            if column not in df.columns:
                continue

            if reference_table not in data:
                continue

            reference_df = data[reference_table]

            if "Id" not in reference_df.columns:
                continue

            source_values = (
                df[column]
                .dropna()
                .astype(str)
                .str.strip()
            )

            source_values = source_values[source_values != ""]

            reference_ids = set(
                reference_df["Id"]
                .dropna()
                .astype(str)
                .str.strip()
            )

            orphan_values = source_values[
                ~source_values.isin(reference_ids)
            ]

            orphan_count = len(orphan_values)
            total_orphans += orphan_count

            print(
                f"\n{table}.{column} -> "
                f"{reference_table}.Id"
            )

            print("Orphan Records:", orphan_count)

            if orphan_count > 0:
                print(
                    "Examples:",
                    orphan_values.head(5).tolist()
                )

    # 6. FINAL SUMMARY

    print("\n" + "=" * 55)
    print("FINAL QUALITY SUMMARY")
    print("=" * 55)

    print("Total Tables:", len(data))
    print("Total Rows:", total_rows)
    print("Total Missing Values:", total_missing)
    print("Total Duplicate Rows:", total_duplicates)
    print("Total Orphan References:", total_orphans)

    print("\nALL TABLES CHECKED SUCCESSFULLY")

finally:
    engine.dispose()