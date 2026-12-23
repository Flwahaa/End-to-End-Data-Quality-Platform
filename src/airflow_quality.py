import pandas as pd

from pathlib import Path
from datetime import datetime


def run_quality_checks():

    # 1. Project paths
    project_path = Path(__file__).resolve().parent.parent

    input_path = (
        project_path
        / "data"
        / "staging"
        / "processed"
    )

    output_path = (
        project_path
        / "data"
        / "staging"
        / "quality_reports"
        / datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    output_path.mkdir(parents=True, exist_ok=True)

    # 2. Load cleaned CSV files
    data = {}

    excluded_files = [
        "cleaning_summary",
        "data_quality_issues"
    ]

    for file in input_path.glob("*.csv"):

        if file.stem in excluded_files:
            continue

        data[file.stem] = pd.read_csv(file)

    if not data:
        raise ValueError("No cleaned CSV files found")

    print("Loaded tables:", len(data))

    # 3. Initialize reports
    quality_summary = []
    quality_issues = []

    total_rows = 0
    total_missing = 0
    total_duplicates = 0
    total_duplicate_ids = 0
    total_orphans = 0

    # 4. Basic data quality checks
    for table, df in data.items():

        rows = len(df)

        missing = int(df.isnull().sum().sum())

        duplicates = int(df.duplicated().sum())

        duplicate_ids = 0

        total_rows += rows
        total_missing += missing
        total_duplicates += duplicates

        # Missing values
        for column in df.columns:

            missing_count = int(df[column].isnull().sum())

            if missing_count > 0:

                quality_issues.append({
                    "Table": table,
                    "Issue": "Missing Values",
                    "Column": column,
                    "Count": missing_count
                })

        # Duplicate rows
        if duplicates > 0:

            quality_issues.append({
                "Table": table,
                "Issue": "Duplicate Rows",
                "Column": "All Columns",
                "Count": duplicates
            })

        # Duplicate IDs
        if "Id" in df.columns:

            duplicate_ids = int(
                df["Id"].duplicated().sum()
            )

            total_duplicate_ids += duplicate_ids

            if duplicate_ids > 0:

                quality_issues.append({
                    "Table": table,
                    "Issue": "Duplicate IDs",
                    "Column": "Id",
                    "Count": duplicate_ids
                })

        quality_summary.append({
            "Table": table,
            "Total Rows": rows,
            "Missing Values": missing,
            "Duplicate Rows": duplicates,
            "Duplicate IDs": duplicate_ids
        })

        print(f"{table}: {rows} rows")

    # 5. CampaignMember validation
    if "campaignmember" in data:

        df = data["campaignmember"]

        if {"LeadId", "ContactId"}.issubset(df.columns):

            both_missing = (
                df["LeadId"].isna()
                & df["ContactId"].isna()
            )

            both_filled = (
                df["LeadId"].notna()
                & df["ContactId"].notna()
            )

            for issue_name, count in [
                ("Both IDs Missing", int(both_missing.sum())),
                ("Both IDs Filled", int(both_filled.sum()))
            ]:

                if count > 0:

                    quality_issues.append({
                        "Table": "campaignmember",
                        "Issue": issue_name,
                        "Column": "LeadId, ContactId",
                        "Count": count
                    })

            print(
                "CampaignMember - Both IDs Missing:",
                int(both_missing.sum())
            )

            print(
                "CampaignMember - Both IDs Filled:",
                int(both_filled.sum())
            )

    # 6. Referential integrity checks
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

            source_values = source_values[
                source_values != ""
            ]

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
                f"{table}.{column} -> "
                f"{reference_table}.Id:",
                orphan_count
            )

            if orphan_count > 0:

                quality_issues.append({
                    "Table": table,
                    "Issue": "Orphan References",
                    "Column": column,
                    "Count": orphan_count
                })

    # 7. Save quality summary
    pd.DataFrame(quality_summary).to_csv(
        output_path / "quality_summary.csv",
        index=False
    )

    # 8. Save quality issues
    pd.DataFrame(
        quality_issues,
        columns=[
            "Table",
            "Issue",
            "Column",
            "Count"
        ]
    ).to_csv(
        output_path / "quality_issues.csv",
        index=False
    )

    # 9. Save final report
    final_report = pd.DataFrame([{
        "Total Tables": len(data),
        "Total Rows": total_rows,
        "Total Missing Values": total_missing,
        "Total Duplicate Rows": total_duplicates,
        "Total Duplicate IDs": total_duplicate_ids,
        "Total Orphan References": total_orphans,
        "Total Issues": len(quality_issues)
    }])

    final_report.to_csv(
        output_path / "final_quality_report.csv",
        index=False
    )

    # 10. Final summary
    print("=" * 55)
    print("FINAL DATA QUALITY REPORT")
    print("=" * 55)

    print("Total Tables:", len(data))
    print("Total Rows:", total_rows)
    print("Missing Values:", total_missing)
    print("Duplicate Rows:", total_duplicates)
    print("Duplicate IDs:", total_duplicate_ids)
    print("Orphan References:", total_orphans)
    print("Issue Categories:", len(quality_issues))

    print("Output Folder:", output_path)

    print("=" * 55)
    print("DATA QUALITY CHECKS COMPLETED")