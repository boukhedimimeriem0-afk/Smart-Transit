#!/usr/bin/env bash
# Deploy Smart Transit to the cluster of the current kubectl context.
#
# Local Minikube (images built by k8s/minikube-build.sh):
#   ./k8s/deploy.sh
# Jenkins / Docker Hub images:
#   IMAGE_PREFIX=<dockerhub-user> IMAGE_TAG=<tag> ./k8s/deploy.sh
#
# Optional: DB_PASSWORD=<password> sets the database password the first time
# (otherwise a random one is generated and kept in the Secret).
set -euo pipefail

cd "$(dirname "$0")/.."
NS=smart-transit
IMAGE_PREFIX="${IMAGE_PREFIX:-smart-transit}"
IMAGE_TAG="${IMAGE_TAG:-local}"

kubectl apply -f k8s/00-namespace.yaml

# Secret: created once, never overwritten (the database volume keeps the first password).
if ! kubectl -n "$NS" get secret smart-transit-db >/dev/null 2>&1; then
  kubectl -n "$NS" create secret generic smart-transit-db \
    --from-literal=DB_PASSWORD="${DB_PASSWORD:-$(openssl rand -hex 16)}"
fi

# db/init.sql (Student 2) stays the single source of the schema.
kubectl -n "$NS" create configmap db-init --from-file=init.sql=db/init.sql \
  --dry-run=client -o yaml | kubectl apply -f -

# Temporary overlay that only changes the image names and tags
# (kustomize needs a relative path to k8s/, so it is created next to it).
overlay="$(mktemp -d "$(pwd)/.k8s-overlay.XXXXXX")"
trap 'rm -rf "$overlay"' EXIT
cat > "$overlay/kustomization.yaml" <<EOF
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../k8s
images:
  - name: booking-service
    newName: ${IMAGE_PREFIX}/booking-service
    newTag: "${IMAGE_TAG}"
  - name: validation-service
    newName: ${IMAGE_PREFIX}/validation-service
    newTag: "${IMAGE_TAG}"
EOF
kubectl apply -k "$overlay"

kubectl -n "$NS" rollout status statefulset/db --timeout=300s
kubectl -n "$NS" rollout status deployment/booking-service --timeout=300s
kubectl -n "$NS" rollout status deployment/validation-service --timeout=300s
kubectl -n "$NS" get pods,svc,hpa
