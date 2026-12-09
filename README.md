# Ansible & Kubernetes (k3s) Database Lab

Automatisierte Verwaltung von **Kubernetes (k3s)** sowie lokalen **Oracle 23ai Free** und **PostgreSQL 16** Instanzen auf Oracle Linux mittels Ansible.

## Enthaltene Playbooks

| Playbook | Beschreibung | Aufruf |
| :--- | :--- | :--- |
| **`playbook-k8s-postgres.yml`** | Deployt PostgreSQL 16 (`alpine`) inkl. PersistentVolume & NodePort (`30432`) auf k3s. | `ansible-playbook -i inventory.ini playbook-k8s-postgres.yml` |
| **`playbook-k8s-backup.yml`** | Richtet einen täglichen Kubernetes `CronJob` (`pg_dump`) auf eigenem PVC ein. | `ansible-playbook -i inventory.ini playbook-k8s-backup.yml` |
| **`playbook-k8s-restore.yml`** | Stellt die PostgreSQL-Datenbank aus dem neuesten (oder gewählten) Backup wieder her. | `ansible-playbook -i inventory.ini playbook-k8s-restore.yml` |
| **`playbook-switch-mode.yml`** | Wechselt ressourcenschonend zwischen Kubernetes-Betrieb (`k8s`) und lokalen DBs (`local`). | `ansible-playbook -i inventory.ini playbook-switch-mode.yml -e "target_mode=k8s" --ask-become-pass` |
| **`playbook-update-dbs.yml`** | Führt System-, Oracle-23ai- und PostgreSQL-Release-Updates via DNF durch. | `ansible-playbook -i inventory.ini playbook-update-dbs.yml --ask-become-pass` |
| **`playbook-k8s-oracle.yml`** | Deployment-Vorlage für Oracle Database 23ai Free auf k3s. | `ansible-playbook -i inventory.ini playbook-k8s-oracle.yml --ask-become-pass` |

## Verbindungsdaten (Kubernetes PostgreSQL)
* **Port (NodePort):** `30432`
* **Datenbank:** `labdb`
* **Benutzer:** `admin`
