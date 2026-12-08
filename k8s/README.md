# Kubernetes deployment – Smart Transit

Owner: Student 5 (Kubernetes and monitoring). Values follow `docs/api-contract.md`.

## What is deployed

Namespace `smart-transit`:

| Object | Name | Details |
|---|---|---|
| ConfigMap | `smart-transit-config` | `DB_HOST=db`, `DB_PORT`, `DB_NAME`, `DB_USER`, `BOOKING_SERVICE_URL=http://booking-service:8000` |
| Secret | `smart-transit-db` | `DB_PASSWORD`, created by `deploy.sh` (random), never committed |
| ConfigMap | `db-init` | built by `deploy.sh` from `db/init.sql` (single source of the schema) |
| StatefulSet + Service | `db` | `postgres:16-alpine`, 1 replica, 1 Gi PersistentVolumeClaim |
| Deployment + Service | `booking-service` | 2 replicas, port 8000, NodePort 30080 |
| Deployment + Service | `validation-service` | 2 replicas, port 8001, NodePort 30081 |
| HorizontalPodAutoscaler | both services | 2 to 5 replicas, CPU target 70 % |

Both services: `livenessProbe` on `/health`, `readinessProbe` on `/ready`, CPU/memory requests and limits,
rolling updates with `maxUnavailable: 0` (no downtime during an update).

Namespace `monitoring` (optional): Prometheus + Grafana from `kube-prometheus-stack`, see `monitoring/`.

## Files

| File | Purpose |
|---|---|
| `00-namespace.yaml` … `05-hpa.yaml` | manifests, applied together through `kustomization.yaml` |
| `secret.example.yaml` | shape of the Secret (example only, not applied) |
| `deploy.sh` | creates the Secret and `db-init`, applies everything, waits for the rollout |
| `minikube-build.sh` | builds both images inside Minikube (no Docker Hub needed) |
| `monitoring/` | Prometheus + Grafana install script and values |

## Run on Minikube

```bash
minikube start --driver=docker --cpus=3 --memory=5120 --addons=metrics-server
./k8s/minikube-build.sh        # builds smart-transit/*-service:local inside Minikube
./k8s/deploy.sh                # deploys and waits until every pod is ready
```

Open the services:

```bash
echo "http://$(minikube ip):30080/docs"   # Booking Service (Swagger)
echo "http://$(minikube ip):30081/docs"   # Validation Service (Swagger)
```

## Deploy images from Docker Hub (Jenkins, Student 4)

`deploy.sh` takes the image names and tag from two variables, so the Jenkins `Deploy` stage only needs:

```bash
IMAGE_PREFIX=<dockerhub-user> IMAGE_TAG=<tag> ./k8s/deploy.sh
```

This deploys `<dockerhub-user>/booking-service:<tag>` and `<dockerhub-user>/validation-service:<tag>`.
Image names to agree on with Student 4: `booking-service` and `validation-service`.

## Scaling and recovery checks

```bash
kubectl -n smart-transit scale deployment booking-service --replicas=4   # manual scaling
kubectl -n smart-transit delete pod -l app=booking-service               # pods are recreated
kubectl -n smart-transit delete pod db-0                                 # data survives (PVC)
kubectl -n smart-transit get hpa                                         # autoscaling status
```

## Monitoring

```bash
./k8s/monitoring/install.sh
echo "http://$(minikube ip):30300"   # Grafana (user admin)
```

Useful dashboards: *Kubernetes / Compute Resources / Namespace (Pods)* with namespace `smart-transit`.
`GET /stats` on the Validation Service gives the business counters (`total_validations`, `rejected`).

## Remove

```bash
kubectl delete namespace smart-transit        # also deletes the database volume
helm -n monitoring uninstall monitoring
```
