import os
import sys
import json
import datetime
import decimal

STAGING_DIR = "/tmp/oracle_staging"

def json_serializer(obj):
    if isinstance(obj, (datetime.datetime, datetime.date)):
        return obj.isoformat()
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    return str(obj)

def map_ora_to_pg_type(ora_type_name):
    t = str(ora_type_name).upper()
    if "NUMBER" in t or "INT" in t or "FLOAT" in t or "DECIMAL" in t:
        return "NUMERIC"
    if "DATE" in t or "TIMESTAMP" in t:
        return "TIMESTAMP"
    return "TEXT"

def export_oracle(ora_user, ora_pwd, ora_dsn, ora_schema, tables):
    import oracledb
    os.makedirs(STAGING_DIR, exist_ok=True)
    report = []

    with oracledb.connect(user=ora_user, password=ora_pwd, dsn=ora_dsn) as conn:
        with conn.cursor() as cur:
            for tbl in tables:
                cur.execute(f"SELECT * FROM {ora_schema}.{tbl}")
                cols = [d[0].lower() for d in cur.description]
                types = [map_ora_to_pg_type(d[1].name) for d in cur.description]
                rows = cur.fetchall()

                payload = {
                    "table": tbl.lower(),
                    "columns": cols,
                    "types": types,
                    "rows": rows
                }
                out_file = os.path.join(STAGING_DIR, f"{tbl.lower()}.json")
                with open(out_file, "w", encoding="utf-8") as f:
                    json.dump(payload, f, default=json_serializer)

                report.append({"table": tbl, "exported_rows": len(rows), "file": out_file})

    print(json.dumps(report, indent=2))

def import_postgres(pg_dsn, tables):
    import psycopg
    report = []

    with psycopg.connect(pg_dsn) as conn:
        with conn.cursor() as cur:
            for tbl in tables:
                in_file = os.path.join(STAGING_DIR, f"{tbl.lower()}.json")
                with open(in_file, "r", encoding="utf-8") as f:
                    payload = json.load(f)

                t_name = payload["table"]
                cols = payload["columns"]
                types = payload["types"]
                rows = payload["rows"]

                col_defs = ", ".join([f"{c} {t}" for c, t in zip(cols, types)])
                cur.execute(f"DROP TABLE IF EXISTS {t_name};")
                cur.execute(f"CREATE TABLE {t_name} ({col_defs});")

                if rows:
                    col_list = ", ".join(cols)
                    with cur.copy(f"COPY {t_name} ({col_list}) FROM STDIN") as copy:
                        for r in rows:
                            copy.write_row(r)

                cur.execute(f"SELECT COUNT(*) FROM {t_name};")
                pg_count = cur.fetchone()[0]

                report.append({
                    "table": t_name,
                    "expected_rows": len(rows),
                    "pg_rows": pg_count,
                    "status": "OK" if len(rows) == pg_count else "FEHLER"
                })
        conn.commit()

    print(json.dumps(report, indent=2))
    if any(r["status"] != "OK" for r in report):
        sys.exit(1)

if __name__ == "__main__":
    mode = sys.argv[1]  # 'export' oder 'import'
    ora_user = os.getenv("ORA_USER", "system")
    ora_pwd = os.getenv("ORA_PWD", "OracleLab2026!")
    ora_dsn = os.getenv("ORA_DSN", "localhost:1521/FREEPDB1")
    ora_schema = os.getenv("ORA_SCHEMA", "SYSTEM")
    pg_dsn = os.getenv("PG_DSN", "postgresql://admin:PostgresLab2026!@localhost:30434/labdb")
    tables = [t.strip() for t in os.getenv("MIGRATE_TABLES", "HELP").split(",") if t.strip()]

    if mode == "export":
        export_oracle(ora_user, ora_pwd, ora_dsn, ora_schema, tables)
    elif mode == "import":
        import_postgres(pg_dsn, tables)
    else:
        print("Usage: migrate_staged.py [export|import]", file=sys.stderr)
        sys.exit(1)
