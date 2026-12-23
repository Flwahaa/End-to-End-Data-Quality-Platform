import pandas as pd

from pathlib import Path
from datetime import datetime


def generate_final_report():

    # 1. Project paths
    project_path = Path(__file__).resolve().parent.parent

    staging_path = project_path / "data" / "staging"

    cleaning_path = staging_path / "processed"

    quality_path = staging_path / "quality_reports"

    reporting_path = staging_path / "final_reports"

    # 2. Find latest quality report
    quality_runs = [
        folder
        for folder in quality_path.iterdir()
        if folder.is_dir()
    ] if quality_path.exists() else []

    if not quality_runs:
        raise FileNotFoundError(
            "No quality reports found. Run quality checks first."
        )

    latest_quality = max(
        quality_runs,
        key=lambda folder: folder.name
    )

    quality_file = (
        latest_quality / "final_quality_report.csv"
    )

    if not quality_file.exists():
        raise FileNotFoundError(
            "Final quality report is missing"
        )

    # 3. Load quality results
    quality_df = pd.read_csv(quality_file)

    if quality_df.empty:
        raise ValueError("Quality report is empty")

    quality = quality_df.iloc[0].to_dict()

    # 4. Load cleaning summary
    cleaning_file = (
        cleaning_path / "cleaning_summary.csv"
    )

    if not cleaning_file.exists():
        raise FileNotFoundError(
            "Cleaning summary is missing"
        )

    cleaning_df = pd.read_csv(cleaning_file)

    # 5. Calculate cleaning statistics
    total_original_rows = int(
        cleaning_df["Original Rows"].sum()
    )

    total_cleaned_rows = int(
        cleaning_df["Cleaned Rows"].sum()
    )

    total_duplicates_removed = int(
        cleaning_df["Duplicates Removed"].sum()
    )

    # 6. Build final executive report
    report = {
        "Report Date": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        "Total Tables": int(
            quality["Total Tables"]
        ),

        "Original Rows": total_original_rows,

        "Cleaned Rows": total_cleaned_rows,

        "Duplicates Removed": total_duplicates_removed,

        "Missing Values": int(
            quality["Total Missing Values"]
        ),

        "Duplicate Rows Remaining": int(
            quality["Total Duplicate Rows"]
        ),

        "Duplicate IDs": int(
            quality["Total Duplicate IDs"]
        ),

        "Orphan References": int(
            quality["Total Orphan References"]
        ),

        "Quality Issue Categories": int(
            quality["Total Issues"]
        )
    }

    # 7. Create unique output folder
    run_folder = (
        reporting_path
        / datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    run_folder.mkdir(
        parents=True,
        exist_ok=False
    )

    # 8. Save executive summary
    report_df = pd.DataFrame([report])

    report_df.to_csv(
        run_folder / "executive_summary.csv",
        index=False
    )

    # 9. Save detailed cleaning results
    cleaning_df.to_csv(
        run_folder / "cleaning_details.csv",
        index=False
    )

    # 10. Save detailed quality results
    quality_summary_file = (
        latest_quality / "quality_summary.csv"
    )

    quality_issues_file = (
        latest_quality / "quality_issues.csv"
    )

    if quality_summary_file.exists():

        pd.read_csv(
            quality_summary_file
        ).to_csv(
            run_folder / "quality_details.csv",
            index=False
        )

    if quality_issues_file.exists():

        pd.read_csv(
            quality_issues_file
        ).to_csv(
            run_folder / "quality_issues.csv",
            index=False
        )

    # 11. Generate readable text report
    with open(
        run_folder / "final_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("FINAL DATA QUALITY REPORT\n")
        file.write("=" * 45 + "\n\n")

        for key, value in report.items():

            file.write(f"{key}: {value}\n")

        file.write("\n")
        file.write("REPORT GENERATION COMPLETED\n")

    # 12. Print final summary
    print("=" * 50)
    print("FINAL PROJECT REPORT")
    print("=" * 50)

    for key, value in report.items():

        print(f"{key}: {value}")

    print("-" * 50)

    print("Output Folder:", run_folder)

    print("REPORT GENERATED SUCCESSFULLY")

    print("=" * 50)