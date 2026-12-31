import csv, os
from pathlib import Path

HERE = Path(__file__).parent
TABLES = ["wallets", "transactions", "meals", "workouts", "runs", "trades"]

def connect():
    db = {"conn": None, "mem": {t: [] for t in TABLES}}
    try:
        import psycopg
        from psycopg.rows import dict_row
        db["conn"] = psycopg.connect(os.getenv("OPTLY_DSN", "dbname=optly"), autocommit=True,
                                     row_factory=dict_row, connect_timeout=3, client_encoding="utf8")
        db["conn"].execute((HERE / "schema.sql").read_text())
    except Exception as e:
        print("PostgreSQL unavailable, using memory:", e)
        db["conn"] = None
    return db

def rows(db, table):
    if db["conn"]:
        return db["conn"].execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
    return db["mem"][table]

def add(db, table, **row):
    if db["conn"]:
        cols = ",".join(row)
        marks = ",".join(["%s"] * len(row))
        db["conn"].execute(f"INSERT INTO {table}({cols}) VALUES({marks})", list(row.values()))
    else:
        db["mem"][table].append({"id": len(db["mem"][table]) + 1, **row})

def set_balance(db, wallet, cents):
    if db["conn"]:
        db["conn"].execute("UPDATE wallets SET balance=%s WHERE id=%s", (cents, wallet["id"]))
    else:
        wallet["balance"] = cents

def append_csv(row):
    path = HERE / "ledger.csv"
    new = not path.exists()
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)

