import os
import sys
import json
import oracledb
import psycopg

# Verbindungsdaten aus Umgebungsvariablen (werden sicher von Ansible uebergeben)
ORA_USER = os.environ["ORA_USER"]
ORA_PWD  = os.environ["ORA_PWD"]
ORA_DSN  = os.environ["ORA_DSN"]
PG_DSN   = os.environ["PG_DSN"]

def main():
    report = {
        "oracle_version": None,
        "postgres_version": None,
        "synced_rows": 0,
        "oracle_total": 0,
        "postgres_total": 0,
        "status": "FAILED"
    }

    try:
        # Gleichzeitige Verbindung zu Oracle und PostgreSQL aufbauen
        with oracledb.connect(user=ORA_USER, password=ORA_PWD, dsn=ORA_DSN) as ora_conn, \
             psycopg.connect(PG_DSN) as pg_conn:

            with ora_conn.cursor() as ora_cur, pg_conn.cursor() as pg_cur:
                # 1. Datenbank-Versionen abfragen
                ora_cur.execute("SELECT version_full FROM v$instance")
                report["oracle_version"] = ora_cur.fetchone()[0]

                pg_cur.execute("SHOW server_version;")
                report["postgres_version"] = pg_cur.fetchone()[0]

                # 2. Neue / geaenderte Zeilen aus Oracle lesen
                ora_cur.execute("SELECT id, name, erstellt_am FROM ansible_test ORDER BY id")
                rows = ora_cur.fetchall()

                # 3. In PostgreSQL einfuegen oder aktualisieren (UPSERT ohne Duplikate)
                for row in rows:
                    pg_cur.execute("""
                        INSERT INTO ansible_test (id, name, erstellt_am)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (id) DO UPDATE SET
                            name = EXCLUDED.name,
                            erstellt_am = EXCLUDED.erstellt_am;
                    """, row)
                
                pg_conn.commit()
                report["synced_rows"] = len(rows)

                # 4. Abgleich: Zeilenanzahl in beiden Datenbanken pruefen
                ora_cur.execute("SELECT COUNT(*) FROM ansible_test")
                report["oracle_total"] = ora_cur.fetchone()[0]

                pg_cur.execute("SELECT COUNT(*) FROM ansible_test")
                report["postgres_total"] = pg_cur.fetchone()[0]

                if report["oracle_total"] == report["postgres_total"]:
                    report["status"] = "OK"

        # JSON-Ausgabe fuer Ansible
        print(json.dumps(report, indent=2))

        if report["status"] != "OK":
            sys.exit(1)

    except Exception as e:
        print(f"Datenbankfehler: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
