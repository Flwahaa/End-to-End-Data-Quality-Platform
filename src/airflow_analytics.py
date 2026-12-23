from pathlib import Path
from datetime import datetime

import pandas as pd


def run_anomaly_analysis():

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
        / "analytics_reports"
        / datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    output_path.mkdir(parents=True, exist_ok=True)

    # 2. Load cleaned datasets
    opportunities = pd.read_csv(input_path / "opportunity.csv")
    accounts = pd.read_csv(input_path / "account.csv")
    campaigns = pd.read_csv(input_path / "campaign.csv")

    # 3. Prepare data types
    opportunities["Amount"] = pd.to_numeric(
        opportunities["Amount"], errors="coerce"
    )

    opportunities["IsWon"] = pd.to_numeric(
        opportunities["IsWon"], errors="coerce"
    ).fillna(0)

    opportunities["IsClosed"] = pd.to_numeric(
        opportunities["IsClosed"], errors="coerce"
    ).fillna(0)

    opportunities["CloseDate"] = pd.to_datetime(
        opportunities["CloseDate"], errors="coerce"
    )

    opportunities["CampaignId"] = (
        opportunities["CampaignId"].astype("string").str.strip()
    )

    opportunities["AccountId"] = (
        opportunities["AccountId"].astype("string").str.strip()
    )

    accounts["Id"] = accounts["Id"].astype("string").str.strip()
    campaigns["Id"] = campaigns["Id"].astype("string").str.strip()

    # 4. Opportunity KPIs
    total_opportunities = len(opportunities)
    total_amount = opportunities["Amount"].sum()

    won = opportunities["IsWon"].eq(1)
    closed = opportunities["IsClosed"].eq(1)
    lost = opportunities["StageName"].eq("Closed Lost")

    total_won = int(won.sum())
    total_lost = int(lost.sum())
    total_closed = int(closed.sum())

    kpi_data = {
        "Metric": [
            "Total Opportunities",
            "Total Opportunity Amount",
            "Won Opportunities",
            "Lost Opportunities",
            "Open Opportunities",
            "Win Rate",
            "Average Opportunity Amount",
            "Won Opportunity Amount",
            "Lost Opportunity Amount",
        ],
        "Value": [
            total_opportunities,
            total_amount,
            total_won,
            total_lost,
            int((~closed).sum()),
            round(total_won / total_closed * 100, 2)
            if total_closed else 0,
            opportunities["Amount"].mean(),
            opportunities.loc[won, "Amount"].sum(),
            opportunities.loc[lost, "Amount"].sum(),
        ],
    }

    pd.DataFrame(kpi_data).to_csv(
        output_path / "opportunity_kpis.csv", index=False
    )

    # 5. Opportunities by Stage
    stage_report = (
        opportunities.groupby("StageName")
        .agg(
            Total_Opportunities=("Id", "count"),
            Total_Amount=("Amount", "sum"),
        )
        .reset_index()
        .sort_values("Total_Opportunities", ascending=False)
    )

    stage_report.to_csv(
        output_path / "opportunities_by_stage.csv", index=False
    )

    # 6. Monthly Opportunity Trend
    dated = opportunities.dropna(subset=["CloseDate"]).copy()

    dated["Month"] = dated["CloseDate"].dt.to_period("M").astype(str)

    monthly_report = (
        dated.groupby("Month")
        .agg(
            Total_Opportunities=("Id", "count"),
            Total_Amount=("Amount", "sum"),
        )
        .reset_index()
        .sort_values("Month")
    )

    monthly_report.to_csv(
        output_path / "monthly_opportunity_trend.csv", index=False
    )

    # 7. Yearly Opportunity Performance
    dated["Year"] = dated["CloseDate"].dt.year

    yearly_report = (
        dated.groupby("Year")
        .agg(
            Total_Opportunities=("Id", "count"),
            Total_Amount=("Amount", "sum"),
            Won=("IsWon", lambda x: x.eq(1).sum()),
            Lost=("StageName", lambda x: x.eq("Closed Lost").sum()),
        )
        .reset_index()
        .sort_values("Year")
    )

    yearly_report.to_csv(
        output_path / "yearly_opportunity_performance.csv", index=False
    )

    # 8. Campaign Performance
    campaign_group = (
        opportunities.dropna(subset=["CampaignId"])
        .groupby("CampaignId")
        .agg(
            Total_Opportunities=("Id", "count"),
            Total_Opportunity_Amount=("Amount", "sum"),
        )
        .reset_index()
    )

    campaign_report = campaigns.merge(
        campaign_group,
        left_on="Id",
        right_on="CampaignId",
        how="left",
    )

    campaign_report[
        ["Total_Opportunities", "Total_Opportunity_Amount"]
    ] = campaign_report[
        ["Total_Opportunities", "Total_Opportunity_Amount"]
    ].fillna(0)

    campaign_report["Total_Opportunities"] = (
        campaign_report["Total_Opportunities"].astype(int)
    )

    campaign_report[
        ["Name", "Total_Opportunities", "Total_Opportunity_Amount"]
    ].sort_values(
        "Total_Opportunity_Amount", ascending=False
    ).to_csv(
        output_path / "campaign_performance.csv", index=False
    )

    # 9. Account Performance
    account_group = (
        opportunities.groupby("AccountId")
        .agg(
            Total_Opportunities=("Id", "count"),
            Total_Opportunity_Amount=("Amount", "sum"),
        )
        .reset_index()
    )

    account_report = accounts.merge(
        account_group,
        left_on="Id",
        right_on="AccountId",
        how="left",
    )

    account_report[
        ["Total_Opportunities", "Total_Opportunity_Amount"]
    ] = account_report[
        ["Total_Opportunities", "Total_Opportunity_Amount"]
    ].fillna(0)

    account_report["Total_Opportunities"] = (
        account_report["Total_Opportunities"].astype(int)
    )

    account_report[
        ["Name", "Total_Opportunities", "Total_Opportunity_Amount"]
    ].sort_values(
        "Total_Opportunity_Amount", ascending=False
    ).to_csv(
        output_path / "account_performance.csv", index=False
    )

    # 10. Account Types
    account_types = (
        accounts.groupby("Type", dropna=False)
        .size()
        .reset_index(name="Total_Accounts")
        .sort_values("Total_Accounts", ascending=False)
    )

    account_types.to_csv(
        output_path / "account_types.csv", index=False
    )

    # 11. Win/Loss by Account Type
    account_opportunities = opportunities.merge(
        accounts[["Id", "Type"]],
        left_on="AccountId",
        right_on="Id",
        how="inner",
        suffixes=("_opportunity", "_account"),
    )

    account_type_report = (
        account_opportunities.groupby("Type_account")
        .agg(
            Won=("IsWon", lambda x: x.eq(1).sum()),
            Lost=("StageName", lambda x: x.eq("Closed Lost").sum()),
            Total_Opportunities=("Id_opportunity", "count"),
        )
        .reset_index()
        .sort_values("Won", ascending=False)
    )

    account_type_report.to_csv(
        output_path / "win_loss_by_account_type.csv", index=False
    )

    # 12. Anomaly Detection
    threshold = 1577835.385

    anomalies = opportunities[
        opportunities["Amount"] > threshold
    ].copy()

    anomalies["Status"] = anomalies.apply(
        lambda row: (
            "Open" if row["IsClosed"] != 1
            else "Closed Won" if row["IsWon"] == 1
            else "Closed Lost"
        ),
        axis=1,
    )

    anomaly_summary = pd.DataFrame({
        "Metric": [
            "Total Opportunities",
            "Total Anomalies",
            "Anomaly Rate",
            "Average Anomaly Amount",
            "Highest Anomaly Amount",
            "Lowest Anomaly Amount",
        ],
        "Value": [
            total_opportunities,
            len(anomalies),
            round(len(anomalies) / total_opportunities * 100, 2)
            if total_opportunities else 0,
            anomalies["Amount"].mean(),
            anomalies["Amount"].max(),
            anomalies["Amount"].min(),
        ],
    })

    anomaly_summary.to_csv(
        output_path / "anomaly_summary.csv", index=False
    )

    anomalies.groupby("Status").size().reset_index(
        name="Total_Anomalies"
    ).to_csv(
        output_path / "anomalies_by_status.csv", index=False
    )

    anomalies.groupby("StageName").size().reset_index(
        name="Total_Anomalies"
    ).to_csv(
        output_path / "anomalies_by_stage.csv", index=False
    )

    anomalies.to_csv(
        output_path / "anomaly_details.csv", index=False
    )

    # 13. Final execution summary
    print("=" * 50)
    print("OPPORTUNITY ANALYTICS REPORT")
    print("=" * 50)
    print("Total Opportunities:", total_opportunities)
    print("Total Opportunity Amount:", round(total_amount, 2))
    print("Won Opportunities:", total_won)
    print("Lost Opportunities:", total_lost)
    print("Campaigns with Opportunities:",
          int((campaign_report["Total_Opportunities"] > 0).sum()))
    print("Accounts with Opportunities:",
          int((account_report["Total_Opportunities"] > 0).sum()))
    print("Anomalies:", len(anomalies))
    print("Reports saved to:", output_path)
    print("=" * 50)

    return str(output_path)