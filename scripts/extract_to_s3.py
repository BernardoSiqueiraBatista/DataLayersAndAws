
from __future__ import annotations
import argparse
import io
import os
from datetime import datetime, timezone

import boto3
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "dbname": os.getenv("POSTGRES_DB", "salesdb"),
    "user": os.getenv("POSTGRES_USER", "app"),
    "password": os.getenv("POSTGRES_PASSWORD", "app"),
}

S3_BUCKET = os.getenv("S3_BUCKET")
S3_PREFIX = os.getenv("S3_BRONZE_PREFIX", "bronze")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# table_name -> column used to detect "new/changed" rows for incremental extraction.
# Tables without a watermark column always do a full extract.
TABLES = {
    "customers": None,
    "products": None,
    "orders": "updated_at",
    "order_items": None,
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def extract_table(conn, table: str, watermark_col: str | None, incremental: bool) -> pd.DataFrame:
    query = f"SELECT * FROM {table}"
    if incremental and watermark_col:
        # Naive 24h watermark for demo purposes. In a real pipeline you'd persist
        # the last successful watermark (e.g. in a small S3/DynamoDB state file)
        # instead of hardcoding a lookback window.
        query += f" WHERE {watermark_col} >= now() - interval '1 day'"
    return pd.read_sql(query, conn)


def upload_parquet(df: pd.DataFrame, table: str, extraction_dt: str, run_ts: str):
    if df.empty:
        print(f"[skip] {table}: no rows to extract")
        return

    buffer = io.BytesIO()
    df.to_parquet(buffer, index=False, engine="pyarrow")
    buffer.seek(0)

    key = f"{S3_PREFIX}/{table}/dt={extraction_dt}/{table}_{run_ts}.parquet"
    s3 = boto3.client("s3", region_name=AWS_REGION)
    s3.upload_fileobj(buffer, S3_BUCKET, key)
    print(f"[ok] {table}: {len(df)} rows -> s3://{S3_BUCKET}/{key}")


def main():
    parser = argparse.ArgumentParser(description="Extract Postgres tables into the S3 bronze layer")
    parser.add_argument("--tables", nargs="*", default=list(TABLES.keys()), help="Subset of tables to extract")
    parser.add_argument("--incremental", action="store_true", help="Only extract rows changed in the last 24h")
    args = parser.parse_args()

    if not S3_BUCKET:
        raise SystemExit("S3_BUCKET is not set. Copy .env.example to .env and fill it in.")

    now = datetime.now(timezone.utc)
    extraction_dt = now.strftime("%Y-%m-%d")
    run_ts = now.strftime("%H%M%S")

    conn = get_connection()
    try:
        for table in args.tables:
            if table not in TABLES:
                print(f"[warn] unknown table '{table}', skipping")
                continue
            df = extract_table(conn, table, TABLES[table], args.incremental)
            upload_parquet(df, table, extraction_dt, run_ts)
    finally:
        conn.close()


if __name__ == "__main__":
    main()