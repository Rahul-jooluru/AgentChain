#!/usr/bin/env python3
"""Initialize database schema and seed demo data."""

import sys
from pathlib import Path

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

ROOT = Path(__file__).resolve().parent.parent.parent
SCHEMA = ROOT / "database" / "schema.sql"
SEED = ROOT / "database" / "seed.sql"

DEFAULT_URL = "postgresql://agentchain:agentchain@localhost:5432/agentchain"


def get_connection_params(url: str) -> dict:
    # postgresql://user:pass@host:port/dbname
    from urllib.parse import urlparse

    parsed = urlparse(url)
    return {
        "host": parsed.hostname or "localhost",
        "port": parsed.port or 5432,
        "user": parsed.username or "agentchain",
        "password": parsed.password or "agentchain",
        "dbname": parsed.path.lstrip("/") or "agentchain",
    }


def ensure_database(url: str):
    params = get_connection_params(url)
    dbname = params.pop("dbname")

    conn = psycopg2.connect(dbname="postgres", **params)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
    if not cur.fetchone():
        cur.execute(f'CREATE DATABASE "{dbname}"')
        print(f"Created database: {dbname}")
    cur.close()
    conn.close()


def run_sql_file(url: str, filepath: Path):
    sql = filepath.read_text(encoding="utf-8")
    params = get_connection_params(url)
    conn = psycopg2.connect(**params)
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    cur.close()
    conn.close()
    print(f"Executed: {filepath.name}")


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    print(f"Using database: {url}")

    ensure_database(url)
    run_sql_file(url, SCHEMA)
    run_sql_file(url, SEED)
    print("Database initialized successfully.")


if __name__ == "__main__":
    main()
