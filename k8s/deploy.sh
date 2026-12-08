#!/usr/bin/env bash
# Deploy Smart Transit to the cluster of the current kubectl context.
#
# Local Minikube (images built by k8s/minikube-build.sh):
#   ./k8s/deploy.sh
#   -> smart-transit/booking-service:local, smart-transit/validation-service:local
#
# Jenkins: the Jenkinsfile already exports DOCKERHUB_USER, BOOKING_IMAGE,
# VALIDATION_IMAGE and IMAGE_TAG, so the Deploy stage is just:
#   sh './k8s/deploy.sh'
#   -> $DOCKERHUB_USER/$BOOKING_IMAGE:$IMAGE_TAG, $DOCKERHUB_USER/$VALIDATION_IMAGE:$IMAGE_TAG
#
# Any value can also be given by hand, e.g.
#   DOCKERHUB_USER=<user> BOOKING_IMAGE=<name> VALIDATION_IMAGE=<name> IMAGE_TAG=<tag> ./k8s/deploy.sh
# (IMAGE_PREFIX, if set, wins over DOCKERHUB_USER.)
#
# Optional: DB_PASSWORD=<password> sets the database password the first time
# (otherwise a random one is generated and kept in the Secret).
set -euo pipefail

cd "$(dirname "$0")/.."
NS=smart-transit
IMAGE_PREFIX="${IMAGE_PREFIX:-${DOCKERHUB_USER:-smart-transit}}"
BOOKING_IMAGE="${BOOKING_IMAGE:-booking-service}"
VALIDATION_IMAGE="${VALIDATION_IMAGE:-validation-service}"
IMAGE_TAG="${IMAGE_TAG:-local}"
echo "Images: ${IMAGE_PREFIX}/${BOOKING_IMAGE}:${IMAGE_TAG} and ${IMAGE_PREFIX}/${VALIDATION_IMAGE}:${IMAGE_TAG}"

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
# Match the names produced by k8s/kustomization.yaml (smart-transit/*), not the raw
# names of the manifests: the base has already renamed them.
images:
  - name: smart-transit/booking-service
    newName: ${IMAGE_PREFIX}/${BOOKING_IMAGE}
    newTag: "${IMAGE_TAG}"
  - name: smart-transit/validation-service
    newName: ${IMAGE_PREFIX}/${VALIDATION_IMAGE}
    newTag: "${IMAGE_TAG}"
EOF
kubectl apply -k "$overlay"

kubectl -n "$NS" rollout status statefulset/db --timeout=300s
kubectl -n "$NS" rollout status deployment/booking-service --timeout=300s
kubectl -n "$NS" rollout status deployment/validation-service --timeout=300s
kubectl -n "$NS" get pods,svc,hpa
