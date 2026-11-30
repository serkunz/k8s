import os
import sys
import oracledb
import psycopg

# Parameter Env. (get from Ansible)
NEW_NAME = os.environ.get("NEW_NAME", "Release Update using Ansible + Python")
TARGET_ID = int(os.environ.get("TARGET_ID", "1"))

# 1. UPDATE Ð² Oracle
def update_oracle():
    ora_user = os.environ["ORA_USER"]
    ora_pwd  = os.environ["ORA_PWD"]
    ora_dsn  = os.environ["ORA_DSN"]

    with oracledb.connect(user=ora_user, password=ora_pwd, dsn=ora_dsn) as conn:
        with conn.cursor() as cur:
            # In Oracle have bind-variables :1, :2 (No Semicolon!)
            cur.execute(
                "UPDATE ansible_test SET name = :1 WHERE id = :2",
                [NEW_NAME, TARGET_ID]
            )
            updated_rows = cur.rowcount
            conn.commit()  # Save Changes!
            print(f"[Oracle] updated Lines: {updated_rows}")

# 2. UPDATE Ð² PostgreSQL
def update_postgres():
    pg_dsn = os.environ["PG_DSN"]

    with psycopg.connect(pg_dsn) as conn:
        with conn.cursor() as cur:
            # In PostgreSQL have a Playsholds %s
            cur.execute(
                "UPDATE ansible_test SET name = %s WHERE id = %s",
                (NEW_NAME, TARGET_ID)
            )
            updated_rows = cur.rowcount
            conn.commit()  # Save changes!
            print(f"[PostgreSQL] Updates Lines: {updated_rows}")

if __name__ == "__main__":
    try:
        update_oracle()
        update_postgres()
    except Exception as e:
        print(f"Error. Run command UPDATE: {e}", file=sys.stderr)
        sys.exit(1)
