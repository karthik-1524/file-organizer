"""
Data Analysis Script - Task 3
Loads a CSV dataset, cleans it, and generates summary statistics + insights.
Uses: Pandas, NumPy, Matplotlib
Dataset: Sample Sales Data (generated inside script — no download needed)
Author: Intern Task 3
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Save plots to files instead of displaying
import matplotlib.pyplot as plt
import os
import logging
import datetime

# ─── Logging Setup ────────────────────────────────────────────────────────────
log_filename = f"data_analysis_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ─── Step 1: Generate Sample CSV Dataset ─────────────────────────────────────
def generate_sample_csv(filename="sales_data.csv"):
    """Create a sample sales dataset with some dirty data for cleaning."""
    np.random.seed(42)
    n = 200

    data = {
        "OrderID":    range(1001, 1001 + n),
        "CustomerName": (
            ["Alice", "Bob", "Charlie", "Diana", "Eve"] * 40
        ),
        "Category":   np.random.choice(["Electronics", "Clothing", "Food", "Books", None], n),
        "Product":    np.random.choice(["Laptop", "Phone", "Shirt", "Rice", "Novel", "Tablet"], n),
        "Quantity":   np.random.choice([1, 2, 3, 4, 5, -1, None], n),  # -1 and None = dirty
        "UnitPrice":  np.random.choice([499.99, 999.99, 29.99, 5.99, 15.99, None], n),
        "Region":     np.random.choice(["North", "South", "East", "West"], n),
        "OrderDate":  pd.date_range("2024-01-01", periods=n, freq="2D").astype(str),
    }

    df = pd.DataFrame(data)
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
    df.to_csv(filename, index=False)
    logger.info(f"Sample CSV generated: {filename} ({n} rows)")
    print(f"\n✅ Sample dataset created: {filename} ({n} rows)")
    return filename

# ─── Step 2: Load CSV ─────────────────────────────────────────────────────────
def load_data(filename):
    logger.info(f"Loading dataset: {filename}")
    try:
        df = pd.read_csv(filename)
        print(f"\n{'='*60}")
        print(f"  DATASET LOADED: {filename}")
        print(f"{'='*60}")
        print(f"  Rows    : {df.shape[0]}")
        print(f"  Columns : {df.shape[1]}")
        print(f"\n  Columns : {list(df.columns)}")
        print(f"\n  First 5 rows:")
        print(df.head().to_string(index=False))
        logger.info(f"Loaded {df.shape[0]} rows, {df.shape[1]} columns.")
        return df
    except FileNotFoundError:
        logger.error(f"File not found: {filename}")
        return None

# ─── Step 3: Data Cleaning ────────────────────────────────────────────────────
def clean_data(df):
    logger.info("Starting data cleaning...")
    print(f"\n{'='*60}")
    print("  DATA CLEANING")
    print(f"{'='*60}")

    original_rows = len(df)

    # Check missing values
    missing = df.isnull().sum()
    print(f"\n  Missing values before cleaning:")
    print(missing[missing > 0].to_string())

    # Drop rows where critical columns are null
    df = df.dropna(subset=["Quantity", "UnitPrice", "Category"])
    logger.info(f"Dropped rows with null Quantity/UnitPrice/Category.")

    # Remove negative quantities (invalid data)
    invalid_qty = len(df[df["Quantity"] < 0])
    df = df[df["Quantity"] >= 0]
    logger.info(f"Removed {invalid_qty} rows with negative Quantity.")

    # Remove duplicate rows
    dupes = df.duplicated().sum()
    df = df.drop_duplicates()
    logger.info(f"Removed {dupes} duplicate rows.")

    # Recalculate TotalPrice after cleaning
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

    # Reset index
    df = df.reset_index(drop=True)

    cleaned_rows = len(df)
    removed = original_rows - cleaned_rows

    print(f"\n  Rows before cleaning : {original_rows}")
    print(f"  Rows after cleaning  : {cleaned_rows}")
    print(f"  Rows removed         : {removed}")
    print(f"\n  Missing values after cleaning:")
    print(df.isnull().sum().to_string())

    logger.info(f"Cleaning complete. {removed} rows removed. {cleaned_rows} rows remaining.")
    return df

# ─── Step 4: Summary Statistics ──────────────────────────────────────────────
def summary_statistics(df):
    logger.info("Generating summary statistics...")
    print(f"\n{'='*60}")
    print("  SUMMARY STATISTICS")
    print(f"{'='*60}")
    print(df[["Quantity", "UnitPrice", "TotalPrice"]].describe().round(2).to_string())

    print(f"\n  Total Revenue    : ₹{df['TotalPrice'].sum():,.2f}")
    print(f"  Average Order    : ₹{df['TotalPrice'].mean():,.2f}")
    print(f"  Highest Order    : ₹{df['TotalPrice'].max():,.2f}")
    print(f"  Lowest Order     : ₹{df['TotalPrice'].min():,.2f}")
    logger.info("Summary statistics generated.")

# ─── Step 5: Grouping & Insights ─────────────────────────────────────────────
def generate_insights(df):
    logger.info("Generating insights...")
    print(f"\n{'='*60}")
    print("  INSIGHTS")
    print(f"{'='*60}")

    # Sales by Category
    cat_sales = df.groupby("Category")["TotalPrice"].sum().sort_values(ascending=False)
    print(f"\n  Revenue by Category:")
    for cat, val in cat_sales.items():
        print(f"    {cat:<15} : ₹{val:,.2f}")

    # Sales by Region
    reg_sales = df.groupby("Region")["TotalPrice"].sum().sort_values(ascending=False)
    print(f"\n  Revenue by Region:")
    for reg, val in reg_sales.items():
        print(f"    {reg:<10} : ₹{val:,.2f}")

    # Top 3 Products
    prod_sales = df.groupby("Product")["TotalPrice"].sum().sort_values(ascending=False).head(3)
    print(f"\n  Top 3 Products by Revenue:")
    for i, (prod, val) in enumerate(prod_sales.items(), 1):
        print(f"    {i}. {prod:<10} : ₹{val:,.2f}")

    # Top Customer
    cust_sales = df.groupby("CustomerName")["TotalPrice"].sum().sort_values(ascending=False)
    print(f"\n  Top Customer: {cust_sales.index[0]} (₹{cust_sales.iloc[0]:,.2f})")

    logger.info("Insights generated.")
    return cat_sales, reg_sales

# ─── Step 6: Generate Graphs ──────────────────────────────────────────────────
def generate_graphs(df, cat_sales, reg_sales):
    logger.info("Generating graphs...")
    os.makedirs("graphs", exist_ok=True)

    # Graph 1: Revenue by Category (Bar Chart)
    plt.figure(figsize=(8, 5))
    cat_sales.plot(kind="bar", color=["#2E75B6", "#1F4E79", "#70AD47", "#ED7D31"])
    plt.title("Revenue by Category", fontsize=14, fontweight="bold")
    plt.xlabel("Category")
    plt.ylabel("Total Revenue (₹)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig("graphs/revenue_by_category.png")
    plt.close()
    print("\n  ✅ Graph saved: graphs/revenue_by_category.png")

    # Graph 2: Revenue by Region (Pie Chart)
    plt.figure(figsize=(6, 6))
    reg_sales.plot(kind="pie", autopct="%1.1f%%", startangle=140,
                   colors=["#2E75B6", "#70AD47", "#ED7D31", "#FFC000"])
    plt.title("Revenue by Region", fontsize=14, fontweight="bold")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig("graphs/revenue_by_region.png")
    plt.close()
    print("  ✅ Graph saved: graphs/revenue_by_region.png")

    # Graph 3: Top Products (Horizontal Bar)
    prod_sales = df.groupby("Product")["TotalPrice"].sum().sort_values()
    plt.figure(figsize=(8, 5))
    prod_sales.plot(kind="barh", color="#2E75B6")
    plt.title("Revenue by Product", fontsize=14, fontweight="bold")
    plt.xlabel("Total Revenue (₹)")
    plt.tight_layout()
    plt.savefig("graphs/revenue_by_product.png")
    plt.close()
    print("  ✅ Graph saved: graphs/revenue_by_product.png")

    logger.info("All 3 graphs saved to graphs/ folder.")

# ─── Step 7: Export Cleaned Data ─────────────────────────────────────────────
def export_cleaned(df):
    df.to_csv("sales_data_cleaned.csv", index=False)
    print(f"\n  ✅ Cleaned data saved: sales_data_cleaned.csv")
    logger.info("Cleaned dataset exported to sales_data_cleaned.csv")

# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("     DATA ANALYSIS SCRIPT - Task 3")
    print("=" * 60)

    print("\nOptions:")
    print("  1. Use built-in sample dataset (recommended)")
    print("  2. Load your own CSV file")

    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        filename = generate_sample_csv()
    elif choice == "2":
        filename = input("Enter full path to your CSV file: ").strip()
    else:
        print("[ERROR] Invalid choice.")
        return

    df = load_data(filename)
    if df is None:
        return

    df = clean_data(df)
    summary_statistics(df)
    cat_sales, reg_sales = generate_insights(df)
    generate_graphs(df, cat_sales, reg_sales)
    export_cleaned(df)

    print(f"\n{'='*60}")
    print(f"  ✅ ANALYSIS COMPLETE!")
    print(f"  Log saved to  : {log_filename}")
    print(f"  Graphs saved  : graphs/ folder")
    print(f"  Clean CSV     : sales_data_cleaned.csv")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
