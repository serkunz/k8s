# Kubernetes & PostgreSQL/Oracle Lab (`serkunz/k8s`)

Automatisierungs-Playbooks und Hilfsskripte für K3s, PostgreSQL HA/Operations und Oracle-Migrationen.

## Struktur

- **`playbooks/postgres-ha/`** – Cluster-Setup, Streaming-Replikation, Failover, Switchover, Rolling Updates & Service-Routing
- **`playbooks/postgres-ops/`** – Komprimierte Backups (`pg_dump -Fc`), Restores, `pg_stat_statements` Monitoring & PgBouncer Pooler
- **`playbooks/migration/`** – Datenmigration von Oracle zu PostgreSQL (`auto_migrate`, `migrate_staged`)
- **`playbooks/system/`** – Oracle-Instanz-Verwaltung, Modus-Umschaltung (K8S vs. Oracle) & OS-Patching
- **`scripts/`** – Python-Skripte für Datenbank-Migration und Synchronisation
