import os
import pandas as pd

from pathlib import Path
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import URL


def clean_staging_data():

    # 1. Project paths
    project_path = Path(__file__).resolve().parent.parent

    output_path = project_path / "data" / "staging" / "processed"
    output_path.mkdir(parents=True, exist_ok=True)

    # 2. PostgreSQL connection
    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "host.docker.internal"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "data_quality_db")
    )

    engine = create_engine(database_url)

    # 3. Reference relationships
    foreign_key_checks = {
        "account": [("ParentId", "account")],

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

    cleaning_summary = []
    quality_issues = []

    try:

        # 4. Load staging tables only
        inspector = inspect(engine)

        staging_tables = [
            table
            for table in inspector.get_table_names(schema="public")
            if table.startswith("stg_")
        ]

        if not staging_tables:
            raise ValueError("No staging tables found")

        data = {}

        for staging_table in staging_tables:

            table_name = staging_table[4:]

            data[table_name] = pd.read_sql_table(
                staging_table,
                engine,
                schema="public"
            )

        print("Staging tables loaded:", len(data))

        # 5. Remove exact duplicates
        cleaned_data = {}

        for table, df in data.items():

            original_rows = len(df)
            duplicate_count = int(df.duplicated().sum())

            cleaned_df = df.drop_duplicates().copy()

            cleaned_data[table] = cleaned_df

            cleaning_summary.append({
                "Table": table,
                "Original Rows": original_rows,
                "Duplicates Found": duplicate_count,
                "Duplicates Removed": original_rows - len(cleaned_df),
                "Cleaned Rows": len(cleaned_df),
                "Missing Values": int(cleaned_df.isnull().sum().sum())
            })

            print(
                f"{table}: {original_rows} -> {len(cleaned_df)} rows"
            )

        # 6. Check orphan references
        for table, checks in foreign_key_checks.items():

            if table not in cleaned_data:
                continue

            df = cleaned_data[table]

            for column, reference_table in checks:

                if column not in df.columns:
                    continue

                if reference_table not in cleaned_data:
                    continue

                reference_df = cleaned_data[reference_table]

                if "Id" not in reference_df.columns:
                    continue

                reference_ids = set(
                    reference_df["Id"]
                    .dropna()
                    .astype(str)
                    .str.strip()
                )

                values = df[column].astype("string").str.strip()

                orphan_mask = (
                    values.notna()
                    & (values != "")
                    & (~values.isin(reference_ids))
                )

                for row_index, row in df[orphan_mask].iterrows():

                    quality_issues.append({
                        "Table": table,
                        "Row Index": row_index,
                        "Issue": "Orphan Reference",
                        "Column": column,
                        "Value": row[column]
                    })

        # 7. Check CampaignMember rules
        if "campaignmember" in cleaned_data:

            df = cleaned_data["campaignmember"]

            if {"LeadId", "ContactId"}.issubset(df.columns):

                both_filled = (
                    df["LeadId"].notna()
                    & df["ContactId"].notna()
                )

                for row_index, row in df[both_filled].iterrows():

                    quality_issues.append({
                        "Table": "campaignmember",
                        "Row Index": row_index,
                        "Issue": "Both LeadId and ContactId are filled",
                        "Column": "LeadId, ContactId",
                        "Value": f"{row['LeadId']} | {row['ContactId']}"
                    })

        # 8. Save cleaned CSV files
        for table, df in cleaned_data.items():

            output_file = output_path / f"{table}.csv"

            df.to_csv(output_file, index=False)

        # 9. Save cleaning summary
        pd.DataFrame(cleaning_summary).to_csv(
            output_path / "cleaning_summary.csv",
            index=False
        )

        # 10. Save quality issues
        pd.DataFrame(
            quality_issues,
            columns=[
                "Table",
                "Row Index",
                "Issue",
                "Column",
                "Value"
            ]
        ).to_csv(
            output_path / "data_quality_issues.csv",
            index=False
        )

        # 11. Final report
        print("=" * 50)
        print("STAGING DATA CLEANING COMPLETED")
        print("Total Tables:", len(cleaned_data))

        print(
            "Original Rows:",
            sum(item["Original Rows"] for item in cleaning_summary)
        )

        print(
            "Duplicates Removed:",
            sum(item["Duplicates Removed"] for item in cleaning_summary)
        )

        print("Quality Issues:", len(quality_issues))
        print("Output Folder:", output_path)
        print("=" * 50)

    finally:
        engine.dispose()