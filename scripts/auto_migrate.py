import os
import sys
import json
import oracledb
import psycopg

ORA_USER   = os.environ["ORA_USER"]
ORA_PWD    = os.environ["ORA_PWD"]
ORA_DSN    = os.environ["ORA_DSN"]
ORA_SCHEMA = os.environ["ORA_SCHEMA"].upper()
PG_DSN     = os.environ["PG_DSN"]
TABLES     = [t.strip().upper() for t in os.environ["TABLES"].split(",")]

def map_oracle_to_pg_type(data_type, data_length, data_precision, data_scale):
    dt = data_type.upper()
    if dt in ("VARCHAR2", "NVARCHAR2", "CHAR", "NCHAR"):
        return f"VARCHAR({data_length})" if data_length else "TEXT"
    elif dt == "NUMBER":
        if data_precision is not None and (data_scale is None or data_scale == 0):
            return "INTEGER" if data_precision <= 9 else "BIGINT"
        elif data_precision is not None and data_scale is not None:
            return f"NUMERIC({data_precision},{data_scale})"
        return "NUMERIC"
    elif dt in ("FLOAT", "BINARY_DOUBLE", "BINARY_FLOAT"):
        return "DOUBLE PRECISION"
    elif dt == "DATE" or dt.startswith("TIMESTAMP"):
        return "TIMESTAMP"
    elif dt in ("CLOB", "NCLOB", "LONG"):
        return "TEXT"
    elif dt in ("BLOB", "RAW", "LONG RAW"):
        return "BYTEA"
    return "TEXT"

def get_primary_keys(ora_cur, schema, table_name):
    ora_cur.execute("""
        SELECT cols.column_name
        FROM all_constraints cons
        JOIN all_cons_columns cols
          ON cons.owner = cols.owner AND cons.constraint_name = cols.constraint_name
        WHERE cons.owner = :1
          AND cons.table_name = :2
          AND cons.constraint_type = 'P'
        ORDER BY cols.position
    """, [schema, table_name])
    return [row.lower() for row in ora_cur.fetchall()]

def auto_create_pg_table(ora_cur, pg_cur, schema, table_name):
    pg_table = table_name.lower()
    ora_cur.execute("""
        SELECT column_name, data_type, data_length, data_precision, data_scale, nullable
        FROM all_tab_columns
        WHERE owner = :1 AND table_name = :2
        ORDER BY column_id
    """, [schema, table_name])
    columns = ora_cur.fetchall()

    if not columns:
        raise ValueError(f"Tabelle {schema}.{table_name} in Oracle nicht gefunden!")

    col_defs = []
    col_names = []
    for col_name, data_type, data_len, data_prec, data_scale, nullable in columns:
        c_lower = col_name.lower()
        pg_type = map_oracle_to_pg_type(data_type, data_len, data_prec, data_scale)
        null_sql = "NOT NULL" if nullable == "N" else ""
        col_defs.append(f"    {c_lower} {pg_type} {null_sql}".strip())
        col_names.append(c_lower)

    pks = get_primary_keys(ora_cur, schema, table_name)
    if pks:
        col_defs.append(f"    PRIMARY KEY ({', '.join(pks)})")

    create_sql = f"CREATE TABLE IF NOT EXISTS {pg_table} (\n" + ",\n".join(col_defs) + "\n);"
    pg_cur.execute(create_sql)
    return col_names

def migrate_table(ora_cur, pg_cur, schema, table_name):
    pg_table = table_name.lower()
    col_names = auto_create_pg_table(ora_cur, pg_cur, schema, table_name)
    col_list = ", ".join(col_names)

    # Zieltabelle vor dem Laden leeren (Idempotenz)
    pg_cur.execute(f"TRUNCATE TABLE {pg_table} CASCADE;")

    # Daten streamen
    ora_cur.execute(f"SELECT {col_list} FROM {schema}.{table_name}")
    with pg_cur.copy(f"COPY {pg_table} ({col_list}) FROM STDIN") as copy:
        while True:
            rows = ora_cur.fetchmany(5000)
            if not rows:
                break
            for row in rows:
                copy.write_row(row)

    # Validierung
    ora_cur.execute(f"SELECT COUNT(*) FROM {schema}.{table_name}")
    ora_count = ora_cur.fetchone()

    pg_cur.execute(f"SELECT COUNT(*) FROM {pg_table}")
    pg_count = pg_cur.fetchone()

    return {
        "table": pg_table,
        "columns": len(col_names),
        "oracle_rows": ora_count,
        "pg_rows": pg_count,
        "status": "OK" if ora_count == pg_count else "FEHLER"
    }

def main():
    report = []
    try:
        with oracledb.connect(user=ORA_USER, password=ORA_PWD, dsn=ORA_DSN) as ora_conn, \
             psycopg.connect(PG_DSN) as pg_conn:
            with ora_conn.cursor() as ora_cur, pg_conn.cursor() as pg_cur:
                for tbl in TABLES:
                    report.append(migrate_table(ora_cur, pg_cur, ORA_SCHEMA, tbl))
            pg_conn.commit()

        print(json.dumps(report, indent=2))
        if any(r["status"] != "OK" for r in report):
            sys.exit(1)

    except Exception as e:
        print(f"Migrationsfehler: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
