# Cloud-Native Kubernetes, PostgreSQL HA & GitOps Lab

Ein vollständig automatisiertes, produktionsnahes Cloud-Native-Lab auf **Kubernetes (k3s)**, orchestriert mit **Ansible**, verwaltet über **GitOps (ArgoCD)** und abgesichert durch **Bitnami Sealed Secrets** sowie **GitHub Actions CI/CD**.

## Architektur-Überblick

```mermaid
flowchart TB
    subgraph DevSecOps["CI/CD & GitOps Control Plane"]
        GH["GitHub Repository (serkunz/k8s)"]
        GHA["GitHub Actions CI<br/>(yamllint + kubeconform)"]
        ARGO["ArgoCD Controller<br/>(Auto-Sync & Self-Heal)"]
        SEAL["Sealed Secrets Controller<br/>(kubeseal Decryption)"]
    end

    subgraph K8s["Kubernetes Cluster (Namespace: postgres-lab)"]
        API["FastAPI Demo App<br/>(NodePort :30800)"]
        SEC["Kubernetes Secrets<br/>(fastapi-db-secret)"]
        PGB["PgBouncer<br/>Connection Pooler (:5432)"]
        PG_RW["PostgreSQL Primary<br/>(Read/Write)"]
        PG_RO["PostgreSQL Replica<br/>(Streaming Replication)"]
        DR["Automated Backups &<br/>DR Restore Verification"]
    end

    subgraph Obs["Observability Stack"]
        PROM["Prometheus & Exporters<br/>(Postgres / PgBouncer)"]
        GRAF["Grafana Live Dashboard<br/>(NodePort :30300)"]
    end

    GH -->|git push| GHA
    GHA -->|Validates Manifests| ARGO
    GH -->|Syncs gitops-apps/| ARGO
    ARGO -->|Deploys| SEAL
    ARGO -->|Deploys| API
    SEAL -->|Decrypts| SEC
    SEC -->|Injects Credentials| API
    API -->|Pooled SQL| PGB
    PGB -->|Write/Read| PG_RW
    PG_RW -.->|WAL Streaming| PG_RO
    PG_RW -->|pg_dump / Restore Test| DR
    PG_RW & PGB -->|Metrics| PROM
    PROM --> GRAF
```

## Kernkomponenten & Features

| Bereich | Technologie | Umsetzung im Repository |
| :--- | :--- | :--- |
| **Infrastructure as Code** | **Ansible** (`kubernetes.core`) | Idempotente Playbooks unter `playbooks/` für Cluster-Setup, Datenbank-Ops, Monitoring und GitOps. |
| **Datenbank & HA** | **PostgreSQL 16 & PgBouncer** | Primary/Replica-Setup mit Read/Write-Routing (`postgres-rw-svc`), Read-Only-Routing (`postgres-ro-svc`) und Connection Pooling (`pgbouncer-svc`). |
| **Backup & Disaster Recovery** | **pg_dump & Restore-Verify** | Automatisierte Backups inklusive isoliertem Restore-Test und Datenintegritätsprüfung (`playbook-k8s-pg-restore-verify.yml`). |
| **GitOps Delivery** | **ArgoCD** | Kontinuierliche Synchronisation aller Manifeste unter `gitops-apps/demo-app/` mit `prune` und `selfHeal`. |
| **Secrets Management** | **Bitnami Sealed Secrets** | Asymmetrische Verschlüsselung sensibler Zugangsdaten via `kubeseal`, sicher versioniert im Git-Repository. |
| **Observability** | **Prometheus & Grafana** | Echtzeit-Überwachung von Datenbank-Metriken, Connection-Pools und Systemressourcen. |
| **CI/CD Pipeline** | **GitHub Actions** | Automatische Syntax- (`yamllint`) und Kubernetes-Schema-Validierung (`kubeconform`) bei jedem Push. |
| **Demo-Applikation** | **Python FastAPI & psycopg** | REST-API (`fastapi-app.yaml`) mit Health- und Live-Datenbank-Check (`/db-check`) über PgBouncer. |

## Repository-Struktur

```text
.
├── .github/workflows/
│   └── gitops-ci.yml                  # CI-Pipeline (YAML-Linting & kubeconform)
├── gitops-apps/demo-app/
│   ├── configmap-gitops-info.yaml     # GitOps-verwaltete Konfiguration
│   ├── fastapi-app.yaml               # FastAPI Demo-Service (NodePort 30800)
│   ├── sealed-secret-demo.yaml        # Verschlüsseltes Demo-Secret
│   └── sealed-secret-fastapi-db.yaml  # Verschlüsselte DB-Credentials für FastAPI
└── playbooks/
    ├── gitops/                        # ArgoCD & Sealed Secrets Installation
    └── postgres-ops/                  # HA-Cluster, PgBouncer, Monitoring & DR-Playbooks
```

## Lokaler Zugriff (SSH Port-Forwarding)

Alle Weboberflächen und APIs sind über lokale SSH-Tunnel erreichbar:

```bash
ssh -L 30443:127.0.0.1:30443 \
    -L 30300:127.0.0.1:30300 \
    -L 30800:127.0.0.1:30800 \
    -p 2222 ansible@127.0.0.1
```

* **ArgoCD UI:** `https://localhost:30443`
* **Grafana Dashboard:** `http://localhost:30300`
* **FastAPI Swagger UI:** `http://localhost:30800/docs`
* **FastAPI Live DB-Check:** `http://localhost:30800/db-check`
