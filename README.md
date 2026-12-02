# Customer Accounts Service

![CI build](https://github.com/Jaimeclaure/ibm_proyecto4/actions/workflows/ci-build.yaml/badge.svg)

A Flask REST API for creating and managing customer accounts. It uses SQLAlchemy
for persistence, Flask-CORS for configurable browser access, and Flask-Talisman
for security response headers.

## Run locally

```shell
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
flask --app service run --host 0.0.0.0 --port 8080
```

The default SQLite database is stored in the Flask instance directory. Set
`DATABASE_URL` to use another SQLAlchemy-supported database. Set
`CORS_ORIGINS` to a comma-separated list of allowed origins; it defaults to
`http://localhost:3000`. Set `TALISMAN_FORCE_HTTPS=true` when HTTPS is provided
directly by the service rather than terminated at a trusted proxy.

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/accounts` | Create an account |
| `GET` | `/api/accounts` | List accounts |
| `GET` | `/api/accounts/<id>` | Read one account |
| `PUT` | `/api/accounts/<id>` | Update an account |
| `DELETE` | `/api/accounts/<id>` | Delete an account |
| `GET` | `/health` | Liveness check |

Account creation requires a non-empty `name` and valid `email`. `phone_number`
is optional and `disabled` defaults to `false`. Email addresses are unique.
Invalid input returns `400`, duplicate email returns `409`, missing accounts
return `404`, and successful deletion returns `204`.

## Test and lint

```shell
nosetests
flake8 service tests
```

## Docker

```shell
docker build -t customer-accounts .
docker run --rm -p 8080:8080 customer-accounts
```

## Kubernetes

Apply the Deployment and Service (and the SQLite persistent volume claim
included in the deployment manifest) with:

```shell
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
```

The service is exposed internally as a ClusterIP on port `8080`. For
multi-replica or high-availability deployments, configure `DATABASE_URL` to
use a shared managed database instead of the single-replica SQLite default.
