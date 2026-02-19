import duckdb
import os

CSV_PATH = r"data\medicaid-provider-spending\medicaid-provider-spending.csv"
PARQUET_PATH = r"data\medicaid-provider-spending\medicaid-provider-spending.parquet"

con = duckdb.connect()

print("=" * 70)
print("INITIAL DATA INSPECTION")
print("=" * 70)

print("\n--- First 5 rows (to see columns and sample data) ---")
df_head = con.execute(f"SELECT * FROM read_csv_auto('{CSV_PATH}') LIMIT 5").fetchdf()
print(df_head.to_string())

print("\n--- Column names and types ---")
desc = con.execute(f"DESCRIBE SELECT * FROM read_csv_auto('{CSV_PATH}')").fetchdf()
print(desc.to_string())

print("\n--- Row count ---")
count = con.execute(f"SELECT COUNT(*) as total_rows FROM read_csv_auto('{CSV_PATH}')").fetchone()
print(f"Total rows: {count[0]:,}")

print("\n--- Converting CSV to Parquet for faster analysis ---")
con.execute(f"""
    COPY (SELECT * FROM read_csv_auto('{CSV_PATH}'))
    TO '{PARQUET_PATH}' (FORMAT PARQUET, COMPRESSION ZSTD)
""")
parquet_size = os.path.getsize(PARQUET_PATH) / (1024**3)
print(f"Parquet file created: {parquet_size:.2f} GB")

print("\n--- Basic summary statistics ---")
summary = con.execute(f"""
    SELECT
        COUNT(*) as total_rows,
        COUNT(DISTINCT BILLING_PROVIDER_NPI_NUM) as unique_billing_providers,
        COUNT(DISTINCT SERVICING_PROVIDER_NPI_NUM) as unique_servicing_providers,
        COUNT(DISTINCT HCPCS_CODE) as unique_procedures,
        MIN(CLAIM_FROM_MONTH) as earliest_month,
        MAX(CLAIM_FROM_MONTH) as latest_month,
        SUM(TOTAL_PAID) as total_medicaid_spending,
        SUM(TOTAL_CLAIMS) as total_claims,
        SUM(TOTAL_UNIQUE_BENEFICIARIES) as total_beneficiary_records
    FROM read_parquet('{PARQUET_PATH}')
""").fetchdf()
print(summary.to_string())

print("\n--- Spending by year ---")
yearly = con.execute(f"""
    SELECT
        LEFT(CLAIM_FROM_MONTH, 4) as year,
        SUM(TOTAL_PAID) as total_spending,
        SUM(TOTAL_CLAIMS) as total_claims,
        COUNT(DISTINCT BILLING_PROVIDER_NPI_NUM) as unique_providers
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY LEFT(CLAIM_FROM_MONTH, 4)
    ORDER BY year
""").fetchdf()
print(yearly.to_string())

print("\n--- Top 20 HCPCS codes by total spending ---")
hcpcs = con.execute(f"""
    SELECT
        HCPCS_CODE,
        SUM(TOTAL_PAID) as total_spending,
        SUM(TOTAL_CLAIMS) as total_claims,
        COUNT(DISTINCT BILLING_PROVIDER_NPI_NUM) as provider_count
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY HCPCS_CODE
    ORDER BY total_spending DESC
    LIMIT 20
""").fetchdf()
print(hcpcs.to_string())

print("\n--- Distribution of total paid per row ---")
dist = con.execute(f"""
    SELECT
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY TOTAL_PAID) as p25,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY TOTAL_PAID) as median,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY TOTAL_PAID) as p75,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY TOTAL_PAID) as p95,
        PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY TOTAL_PAID) as p99,
        MAX(TOTAL_PAID) as max_paid,
        AVG(TOTAL_PAID) as mean_paid
    FROM read_parquet('{PARQUET_PATH}')
""").fetchdf()
print(dist.to_string())

print("\nDone! Data is ready for exploration.")
