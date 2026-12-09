[![Ansible [![Ansible & Python CI Check](https://github.com)](https://github.com) Python CI Check](https://github.com)](https://github.com)

# Ansible, Kubernetes (k3s) & Database Automation Lab

Umfassende Automatisierung für **Kubernetes (k3s)**, **Oracle Database 23ai Free** und **PostgreSQL 16** (inkl. Datenmigration, Sync, Backup/Restore und Patching) auf Oracle Linux.

## Repository-Struktur

* **`playbooks/`** – Alle Ansible-Playbooks für Kubernetes, Datenbank-Migration, Updates und Betriebsmodi
* **`scripts/`** – Python-Skripte für Datenmigration (`auto_migrate.py`, `migrate_data.py`), Synchronisation (`db_sync.py`) und SQL-Ausführung
* **`sql/`** – SQL-Skripte und Abfragen (`abfrage.sql`)
* **`group_vars/` & `inventory.ini`** – Zentrale Variablen und Host-Konfiguration

---

## Playbooks im Überblick (`playbooks/`)

### 1. Kubernetes (k3s) & Container-Datenbanken

| Playbook | Beschreibung | Aufruf |
| :--- | :--- | :--- |
| **`playbook-k8s-postgres.yml`** | Deployt PostgreSQL 16 (`alpine`) inkl. PVC & NodePort (`30432`) auf k3s. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-postgres.yml` |
| **`playbook-k8s-backup.yml`** | Richtet einen täglichen Kubernetes `CronJob` (`pg_dump`) auf eigenem PVC ein. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-backup.yml` |
| **`playbook-k8s-restore.yml`** | Stellt die PostgreSQL-DB aus dem neuesten (oder gewählten) Backup wieder her. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-restore.yml` |
| **`playbook-k8s-oracle.yml`** | Deployment-Vorlage für Oracle Database 23ai Free auf k3s. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-oracle.yml --ask-become-pass` |

### 2. System-Management, Patching & Migration

| Playbook | Beschreibung | Aufruf |
| :--- | :--- | :--- |
| **`playbook-switch-mode.yml`** | Wechselt ressourcenschonend zwischen Kubernetes (`k8s`) und lokalen DBs (`local`). | `ansible-playbook -i inventory.ini playbooks/playbook-switch-mode.yml -e "target_mode=k8s" --ask-become-pass` |
| **`playbook-update-dbs.yml`** | Führt System-, Oracle-23ai- und PostgreSQL-Release-Updates via DNF durch. | `ansible-playbook -i inventory.ini playbooks/playbook-update-dbs.yml --ask-become-pass` |
| **`patch_oracle_linux.yml`** | Patch-Management für Oracle Linux. | `ansible-playbook -i inventory.ini playbooks/patch_oracle_linux.yml --ask-become-pass` |
| **`auto_migrate.yml` / `migrate_oracle_to_pg.yml`** | Automatisierte Datenmigration von Oracle nach PostgreSQL. | `ansible-playbook -i inventory.ini playbooks/auto_migrate.yml` |
| **`run_db_sync.yml` / `run_python_app.yml`** | Datenbank-Synchronisation und Python-App-Ausführung. | `ansible-playbook -i inventory.ini playbooks/run_db_sync.yml` |

### 3. High Availability & Failover (PostgreSQL Streaming Replication)

| Playbook | Beschreibung | Aufruf |
| :--- | :--- | :--- |
| **`playbook-k8s-pg-ha.yml`** | Richtet PostgreSQL Streaming Replication (Primary + Read-Replica auf Port `30433`) ein. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-pg-ha.yml` |
| **`playbook-k8s-pg-failover.yml`** | Simuliert Primary-Ausfall und befördert die Replica per `pg_promote()` zum neuen Primary. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-pg-failover.yml` |

| **`playbook-k8s-pg-switchover.yml`** | Führt einen geordneten Switchover & Rejoin eines ausgefallenen Primary durch. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-pg-switchover.yml` |
| **`playbook-k8s-pg-route.yml`** | Routet feste Service-Ports (`30434` R/W, `30435` R/O) dynamisch auf Primary & Replica. | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-pg-route.yml` |
| **`playbook-k8s-pg-rolling-update.yml`** | Out-of-Place Rolling Update (zuerst Replica + Health-Check, danach Primary). | `ansible-playbook -i inventory.ini playbooks/playbook-k8s-pg-rolling-update.yml --ask-become-pass` |
| **`playbook-migrate-oracle-to-k8s.yml`** | Ressourcenschonende 2-Phasen-Migration (Oracle 23ai -> Staging -> K8s PostgreSQL). | `ansible-playbook -i inventory.ini playbooks/playbook-migrate-oracle-to-k8s.yml --ask-become-pass` |
