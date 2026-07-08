# Deployment

Two supported paths: Docker Compose for local development and
Kubernetes (Helm / Terraform) for production.

## Local (Docker Compose)

```bash
cp .env.example .env          # then set a Fernet key and admin password
docker compose up airflow-init
docker compose up -d
open http://localhost:8080    # login with _AIRFLOW_WWW_USER_* from .env
```

Services: `postgres`, `airflow-init` (db migrate + create admin),
`airflow-webserver`, `airflow-scheduler`, `airflow-triggerer`. DAGs are
bind-mounted from `src/dags/`, so edits are picked up without a rebuild.

Tear down (including volumes):

```bash
docker compose down -v
```

## Production (Kubernetes)

### Option A — Terraform (official chart)

```bash
cd terraform
terraform init
terraform apply -var="admin_password=<secure-password>"
terraform output port_forward_command
```

Key variables (`terraform/variables.tf`): `namespace`, `chart_version`,
`executor` (default `KubernetesExecutor`), `admin_password` (sensitive).

### Option B — Helm umbrella chart

`helm/` is an umbrella chart that depends on the official Apache Airflow chart
and layers the defaults in `helm/values.yaml`:

```bash
helm dependency update helm
helm upgrade --install airflow helm --namespace airflow --create-namespace \
  --set airflow.webserver.defaultUser.password=<secure-password>
```

## Configuration

All Airflow settings can be overridden with `AIRFLOW__<SECTION>__<KEY>`
environment variables (see `.env.example` and `config/airflow.cfg`). Provide the
Fernet key and admin password via secrets in production — never commit them.
