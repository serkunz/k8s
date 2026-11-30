import os, sys, json, oracledb, psycopg

ORA_USER = os.environ["ORA_USER"]
ORA_PWD  = os.environ["ORA_PWD"]
ORA_DSN  = os.environ["ORA_DSN"]
ORA_SCHEMA = os.environ["ORA_SCHEMA"].upper()
PG_DSN   = os.environ["PG_DSN"]
TABLES   = [t.strip().upper() for t in os.environ["TABLES"].split(",")]

def migrate_table(ora_cur, pg_cur, table_name):
    pg_table = table_name.lower()
    ora_cur.execute("""
        SELECT column_name FROM all_tab_columns
        WHERE owner = :1 AND table_name = :2
        ORDER BY column_id
    """, [ORA_SCHEMA, table_name])
    cols = [row[0].lower() for row in ora_cur.fetchall()]
    if not cols:
        raise ValueError(f"Tabelle {ORA_SCHEMA}.{table_name} nicht gefunden!")

    col_list = ", ".join(cols)
    pg_cur.execute(f"TRUNCATE TABLE {pg_table} CASCADE;")
    ora_cur.execute(f"SELECT {col_list} FROM {ORA_SCHEMA}.{table_name}")

    with pg_cur.copy(f"COPY {pg_table} ({col_list}) FROM STDIN") as copy:
        while True:
            rows = ora_cur.fetchmany(5000)
            if not rows:
                break
            for row in rows:
                copy.write_row(row)

    ora_cur.execute(f"SELECT COUNT(*) FROM {ORA_SCHEMA}.{table_name}")
    ora_count = ora_cur.fetchone()[0]

    pg_cur.execute(f"SELECT COUNT(*) FROM {pg_table}")
    pg_count = pg_cur.fetchone()[0]

    status = "OK" if ora_count == pg_count else "FEHLER"
    return {"table": pg_table, "oracle_rows": ora_count, "pg_rows": pg_count, "status": status}

def main():
    results = []
    with oracledb.connect(user=ORA_USER, password=ORA_PWD, dsn=ORA_DSN) as ora_conn:
        with psycopg.connect(PG_DSN) as pg_conn:
            with ora_conn.cursor() as ora_cur, pg_conn.cursor() as pg_cur:
                for tbl in TABLES:
                    results.append(migrate_table(ora_cur, pg_cur, tbl))
            pg_conn.commit()

    print(json.dumps(results, indent=2))
    if any(r["status"] != "OK" for r in results):
        sys.exit(1)

if __name__ == "__main__":
    main()
