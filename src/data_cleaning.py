import os
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

project_path = Path(__file__).resolve().parent.parent
load_dotenv(project_path / ".env")

password = os.getenv("DB_PASSWORD")

if not password:
    raise ValueError("Database password is missing in .env")

# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER", "postgres"),
    password=password,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "data_quality_db")
)

engine = create_engine(database_url)

# ==========================================
# 3. OUTPUT FOLDERS
# ==========================================

processed_path = project_path / "data" / "processed"
processed_path.mkdir(parents=True, exist_ok=True)

# ==========================================
# 4. REFERENCE RELATIONSHIPS
# ==========================================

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

# ==========================================
# 5. REPORT STORAGE
# ==========================================

cleaning_summary = []
quality_issues = []

try:

    print("=" * 55)
    print("DATA CLEANING PROCESS")
    print("=" * 55)

    # Load all tables
    data = {}

    for table in foreign_key_checks:
        pass

    from sqlalchemy import inspect

    inspector = inspect(engine)
    tables = inspector.get_table_names(schema="public")

    for table in tables:
        data[table] = pd.read_sql_table(
            table,
            engine,
            schema="public"
        )

    cleaned_data = {}

    print("\nAll database tables loaded successfully.")
    # ==========================================
    # 6. REMOVE EXACT DUPLICATE ROWS
    # ==========================================

    for table, df in data.items():

        original_rows = len(df)

        duplicate_count = int(df.duplicated().sum())

        cleaned_df = df.drop_duplicates().copy()

        cleaned_data[table] = cleaned_df

        removed_rows = original_rows - len(cleaned_df)

        cleaning_summary.append({
            "Table": table,
            "Original Rows": original_rows,
            "Duplicates Found": duplicate_count,
            "Duplicates Removed": removed_rows,
            "Cleaned Rows": len(cleaned_df),
            "Missing Values": int(cleaned_df.isnull().sum().sum())
        })

        print(f"\nTable: {table}")
        print("Original Rows:", original_rows)
        print("Duplicates Removed:", removed_rows)
        print("Cleaned Rows:", len(cleaned_df))

    # ==========================================
    # 7. CHECK ORPHAN REFERENCES
    # ==========================================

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
                values.notna() &
                (values != "") &
                (~values.isin(reference_ids))
            )

            orphan_rows = df[orphan_mask]

            for row_index, row in orphan_rows.iterrows():

                quality_issues.append({
                    "Table": table,
                    "Row Index": row_index,
                    "Issue": "Orphan Reference",
                    "Column": column,
                    "Value": row[column]
                })

            print(
                f"\n{table}.{column}: "
                f"{int(orphan_mask.sum())} orphan references"
            )

    # ==========================================
    # 8. CHECK CAMPAIGN MEMBER RULES
    # ==========================================

    if "campaignmember" in cleaned_data:

        df = cleaned_data["campaignmember"]

        both_filled = (
            df["LeadId"].notna() &
            df["ContactId"].notna()
        )

        for row_index, row in df[both_filled].iterrows():

            quality_issues.append({
                "Table": "campaignmember",
                "Row Index": row_index,
                "Issue": "Both LeadId and ContactId are filled",
                "Column": "LeadId, ContactId",
                "Value": f"{row['LeadId']} | {row['ContactId']}"
            })

        print(
            "\nCampaignMember records with both IDs filled:",
            int(both_filled.sum())
        )
        # ==========================================
    # 9. SAVE CLEANED DATA
    # ==========================================

    for table, df in cleaned_data.items():

        output_file = processed_path / f"{table}.csv"

        df.to_csv(output_file, index=False)

        print(f"Saved: {output_file.name}")

    # ==========================================
    # 10. SAVE CLEANING SUMMARY
    # ==========================================

    summary_df = pd.DataFrame(cleaning_summary)

    summary_df.to_csv(
        processed_path / "cleaning_summary.csv",
        index=False
    )

    # ==========================================
    # 11. SAVE QUALITY ISSUES
    # ==========================================

    issues_df = pd.DataFrame(
        quality_issues,
        columns=[
            "Table",
            "Row Index",
            "Issue",
            "Column",
            "Value"
        ]
    )

    issues_df.to_csv(
        processed_path / "data_quality_issues.csv",
        index=False
    )

    # ==========================================
    # 12. FINAL REPORT
    # ==========================================

    print("\n" + "=" * 55)
    print("DATA CLEANING COMPLETED")
    print("=" * 55)

    print("Total Tables:", len(cleaned_data))

    print(
        "Total Original Rows:",
        sum(item["Original Rows"] for item in cleaning_summary)
    )

    print(
        "Total Duplicate Rows Removed:",
        sum(item["Duplicates Removed"] for item in cleaning_summary)
    )

    print("Total Remaining Rows:", sum(len(df) for df in cleaned_data.values()))

    print("Total Quality Issues:", len(quality_issues))

    print("\nOutput Folder:", processed_path)

finally:
    engine.dispose()