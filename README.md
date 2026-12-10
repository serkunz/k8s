# Kubernetes & Database Engineering Lab (`serkunz/k8s`)

Automatisierungs-Playbooks (Ansible) und Python-Tooling für **K3s**, **PostgreSQL High Availability**, **Connection Pooling**, **Database Operations** und **Oracle-zu-PostgreSQL-Migrationen**.

## Highlights & Architektur

- **PostgreSQL High Availability (`playbooks/postgres-ha/`)**
  - Aufbau eines Primary-/Read-Replica-Clusters auf Kubernetes (K3s) mit Streaming-Replikation.
  - Automatisierter **Switchover**, **Failover**, **Rolling Updates** (Zero-Downtime-Strategie) und dynamisches **Read/Write-Service-Routing** (`postgres-rw-svc` / `postgres-ro-svc`).
- **Database Operations & Performance (`playbooks/postgres-ops/`)**
  - **Connection Pooling** mit **PgBouncer** (`transaction`-Mode) vor dem Primary.
  - **Slow-Query-Monitoring** via `pg_stat_statements` und Index-Analyse (`EXPLAIN ANALYZE`).
  - Automatisierte, komprimierte Backups (`pg_dump -Fc`) inklusive Retention-Cleanup und Restore-Workflows.
- **Oracle Data Guard Simulation (`playbooks/oracle-dg/`)**
  - Leichtgewichtige Kubernetes-Simulation für **Primary + Physical Standby** (SCN-Tracking, Redo-Shipping, `MRP0` Recovery und Live-Switchover).
- **Oracle-to-PostgreSQL Migration (`playbooks/migration/` & `scripts/`)**
  - Automatisierte Schema- und Datenmigration sowie Synchronisation mit Python (`oracledb`, `psycopg`).
- **System & Ressourcen-Management (`playbooks/system/`)**
  - Ressourcen-Checks (`CPU`/`RAM`), Modus-Umschaltung zwischen lokalen Oracle-Instanzen und K3s sowie OS-Patching.
- **CI/CD Qualitätssicherung (`.github/workflows/`)**
  - Automatischer Syntax-Check (`ansible-playbook --syntax-check`), Linting (`ansible-lint`) und Python-Bytecode-Check (`py_compile`) bei jedem Push.

## Hinweis zu Sicherheit & Zugangsdaten

> **Security Note:** Dieses Repository dient als technisches Homelab- und Portfolio-Projekt. Alle enthaltenen Passwörter (z. B. `*Lab2026!`) und IP-Adressen (`192.168.122.x`, `10.42.0.0/16`) sind reine **Demo-Platzhalter** für eine isolierte lokale K3s-Umgebung. Sensible Werte werden zur Laufzeit über Umgebungsvariablen (`PGPASSWORD`, `ORA_PWD`) oder Kubernetes Secrets injiziert.
