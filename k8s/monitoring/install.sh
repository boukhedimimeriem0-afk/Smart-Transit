#!/usr/bin/env bash
# Install Prometheus + Grafana (kube-prometheus-stack) in the "monitoring" namespace.
# Grafana: http://<minikube ip>:30300  (user admin, password printed at the end)
# Prometheus: http://<minikube ip>:30090
set -euo pipefail

cd "$(dirname "$0")"
NS=monitoring

kubectl create namespace "$NS" --dry-run=client -o yaml | kubectl apply -f -

# Grafana admin password: generated once, kept in a Secret, never committed.
if ! kubectl -n "$NS" get secret grafana-admin >/dev/null 2>&1; then
  kubectl -n "$NS" create secret generic grafana-admin \
    --from-literal=admin-user=admin \
    --from-literal=admin-password="${GRAFANA_PASSWORD:-$(openssl rand -hex 12)}"
fi

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo update prometheus-community >/dev/null

helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \
  --namespace "$NS" -f values.yaml --wait --timeout 15m

kubectl -n "$NS" get pods
echo
echo "Grafana password: kubectl -n $NS get secret grafana-admin -o jsonpath='{.data.admin-password}' | base64 -d; echo"
