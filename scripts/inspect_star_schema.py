import sqlite3
import pandas as pd

conn = sqlite3.connect('data/database/cashew_trade.db')

tables = [
    'dim_date',
    'dim_product',
    'dim_customer',
    'dim_supplier',
    'fact_sales_item',
    'fact_purchase_item',
    'fact_inventory_daily',
    'fact_unmet_demand',
    'fact_stock_age_monthly',
    'fact_ar_aging_monthly'
]

print("=" * 80)
print("STAR SCHEMA INSPECTION")
print("=" * 80)

for t in tables:
    df = pd.read_sql_query(f"SELECT * FROM {t} LIMIT 5", conn)
    count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"\nTABLE / VIEW: {t} (Total Rows: {count:,})")
    print("-" * 50)
    for col in df.columns:
        sample_val = df[col].iloc[0] if len(df) > 0 else None
        dtype = type(sample_val).__name__ if sample_val is not None else "None"
        print(f"  {col:<28} | sample: {repr(sample_val)[:30]:<30} | type: {dtype}")

print("\nAll 10 star schema tables successfully inspected.")

