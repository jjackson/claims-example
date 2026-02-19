import duckdb

PARQUET_PATH = r"data\medicaid-provider-spending\medicaid-provider-spending.parquet"
con = duckdb.connect()

print("=" * 70)
print("MEDICAID PROVIDER SPENDING - DATA EXPLORATION")
print("=" * 70)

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

print("\n\n--- Spending by year ---")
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

print("\n\n--- Top 20 HCPCS codes by total spending ---")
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

print("\n\n--- Distribution of TOTAL_PAID per row ---")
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

print("\n\n--- Billing vs Servicing provider mismatch rate ---")
mismatch = con.execute(f"""
    SELECT
        COUNT(*) as total_rows,
        SUM(CASE WHEN BILLING_PROVIDER_NPI_NUM != SERVICING_PROVIDER_NPI_NUM THEN 1 ELSE 0 END) as mismatched,
        ROUND(100.0 * SUM(CASE WHEN BILLING_PROVIDER_NPI_NUM != SERVICING_PROVIDER_NPI_NUM THEN 1 ELSE 0 END) / COUNT(*), 2) as mismatch_pct
    FROM read_parquet('{PARQUET_PATH}')
""").fetchdf()
print(mismatch.to_string())

print("\n\n--- Top 20 providers by total Medicaid payments received ---")
top_providers = con.execute(f"""
    SELECT
        BILLING_PROVIDER_NPI_NUM,
        SUM(TOTAL_PAID) as total_spending,
        SUM(TOTAL_CLAIMS) as total_claims,
        SUM(TOTAL_UNIQUE_BENEFICIARIES) as total_beneficiaries,
        COUNT(DISTINCT HCPCS_CODE) as procedure_diversity,
        MIN(CLAIM_FROM_MONTH) as first_month,
        MAX(CLAIM_FROM_MONTH) as last_month
    FROM read_parquet('{PARQUET_PATH}')
    GROUP BY BILLING_PROVIDER_NPI_NUM
    ORDER BY total_spending DESC
    LIMIT 20
""").fetchdf()
print(top_providers.to_string())

print("\n\nExploration complete!")
