from pathlib import Path
import pandas as pd


def build_sales_summary(input_csv: Path, output_xlsx: Path) -> None:
    df = pd.read_csv(input_csv)

    # 1. Clean text and dates
    df["region"] = df["region"].astype(str).str.strip().str.title()
    df["product"] = df["product"].astype(str).str.strip()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_date", "order_id"])

    # 2. Remove exact duplicates
    df = df.drop_duplicates(subset=["order_id"], keep="first").copy()

    # 3. Recompute financial fields safely
    for col in ["units_sold", "unit_price", "unit_cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["revenue"] = df["units_sold"] * df["unit_price"]
    df["cost"] = df["units_sold"] * df["unit_cost"]
    df["profit"] = df["revenue"] - df["cost"]
    df["year_month"] = df["order_date"].dt.to_period("M").astype(str)

    # 4. Aggregations
    by_region = (
        df.groupby("region", as_index=False)[["revenue", "cost", "profit", "units_sold"]]
        .sum()
        .sort_values("profit", ascending=False)
    )
    by_product = (
        df.groupby("product", as_index=False)[["revenue", "cost", "profit", "units_sold"]]
        .sum()
        .sort_values("profit", ascending=False)
    )
    by_month = (
        df.groupby("year_month", as_index=False)[["revenue", "cost", "profit"]]
        .sum()
        .sort_values("profit", ascending=True)
    )

    kpis = pd.DataFrame({
        "Metric": [
            "Total Revenue",
            "Total Profit",
            "Top Region",
            "Most Profitable Product",
            "Weakest Month",
        ],
        "Value": [
            round(df["revenue"].sum(), 2),
            round(df["profit"].sum(), 2),
            by_region.iloc[0]["region"],
            by_product.iloc[0]["product"],
            by_month.iloc[0]["year_month"],
        ],
    })

    # 5. Export multi-sheet Excel summary
    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
        kpis.to_excel(writer, sheet_name="Executive_KPIs", index=False)
        by_region.to_excel(writer, sheet_name="By_Region", index=False)
        by_product.to_excel(writer, sheet_name="By_Product", index=False)
        by_month.to_excel(writer, sheet_name="By_Month_Asc", index=False)
        df.to_excel(writer, sheet_name="Cleaned_Data", index=False)

    print(f"Report generated: {output_xlsx}")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    src = base.parent / "01_sales_performance_dashboard" / "sales_data.csv"
    dst = base / "sales_summary_report.xlsx"
    build_sales_summary(src, dst)
