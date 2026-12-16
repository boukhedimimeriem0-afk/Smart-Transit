#!/usr/bin/env bash
# Set up a one-node Minikube cluster on the VM that runs Jenkins, so the
# pipeline's Deploy stage can run k8s/deploy.sh.
#
# Run it as your normal user (not with sudo), from the repository root:
#   bash k8s/setup-minikube.sh
# sudo is used only to install kubectl and minikube, and to test Jenkins' access.
set -euo pipefail

NS=smart-transit
KUBECONFIG_OUT="${KUBECONFIG_OUT:-$HOME/kubeconfig-jenkins}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

step() { printf '\n== %s\n' "$*"; }
fail() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || fail "run this script as your normal user, without sudo"

step "1/6 Checking the VM"
cpus="$(nproc)"
mem_mb="$(awk '/MemTotal/ {print int($2 / 1024)}' /proc/meminfo)"
echo "CPUs: $cpus, RAM: ${mem_mb} MB"
[ "$cpus" -ge 2 ] || fail "Minikube needs at least 2 CPUs: give the VM more CPUs"
[ "$mem_mb" -ge 4000 ] || fail "the VM has less than 4 GB of RAM: give it at least 6 GB"
command -v docker >/dev/null || fail "docker is not installed"
docker info >/dev/null 2>&1 \
  || fail "your user cannot use docker: run 'sudo usermod -aG docker \$USER', log out and back in"
# Leave enough memory for Jenkins and the OS.
if [ "$mem_mb" -ge 7500 ]; then MK_MEM=4096; else MK_MEM=2200; fi
[ "$mem_mb" -ge 6000 ] || echo "WARNING: under 6 GB of RAM, Jenkins and Minikube together may be slow"

step "2/6 Installing kubectl and minikube"
arch="$(dpkg --print-architecture 2>/dev/null || echo amd64)"
if ! command -v kubectl >/dev/null; then
  ver="$(curl -fsSL https://dl.k8s.io/release/stable.txt)"
  curl -fsSLo "$tmp/kubectl" "https://dl.k8s.io/release/${ver}/bin/linux/${arch}/kubectl"
  sudo install -m 0755 "$tmp/kubectl" /usr/local/bin/kubectl
fi
if ! command -v minikube >/dev/null; then
  curl -fsSLo "$tmp/minikube" \
    "https://github.com/kubernetes/minikube/releases/latest/download/minikube-linux-${arch}"
  sudo install -m 0755 "$tmp/minikube" /usr/local/bin/minikube
fi
echo "kubectl: $(command -v kubectl)"
echo "minikube: $(minikube version --short)"

step "3/6 Starting the cluster (a few minutes the first time)"
if minikube status --format '{{.APIServer}}' 2>/dev/null | grep -q Running; then
  echo "Minikube is already running"
else
  minikube start --driver=docker --cpus=2 --memory="$MK_MEM" --embed-certs \
    --wait=all --wait-timeout=10m
fi
minikube addons enable metrics-server
kubectl --context=minikube wait --for=condition=Ready node --all --timeout=300s

step "4/6 Preparing the $NS namespace and the database password"
kubectl --context=minikube create namespace "$NS" --dry-run=client -o yaml \
  | kubectl --context=minikube apply -f -
if kubectl --context=minikube -n "$NS" get secret smart-transit-db >/dev/null 2>&1; then
  echo "Secret smart-transit-db already exists"
else
  kubectl --context=minikube -n "$NS" create secret generic smart-transit-db \
    --from-literal=DB_PASSWORD="$(openssl rand -hex 16)"
fi

step "5/6 Writing the kubeconfig file for Jenkins"
(umask 077; kubectl config view --context=minikube --minify --flatten > "$KUBECONFIG_OUT")
echo "Written: $KUBECONFIG_OUT"
echo "API server: $(kubectl config view --context=minikube --minify -o jsonpath='{.clusters[0].cluster.server}')"

step "6/6 Checking that Jenkins can reach the cluster"
jenkins_ok=no
if systemctl is-active --quiet jenkins 2>/dev/null; then
  echo "Jenkins runs as a service on this VM"
  if sudo -u jenkins sh -c 'command -v kubectl' >/dev/null; then
    sudo install -o jenkins -m 0600 "$KUBECONFIG_OUT" /tmp/kubeconfig-probe
    sudo -u jenkins kubectl --kubeconfig /tmp/kubeconfig-probe get nodes && jenkins_ok=yes
    sudo rm -f /tmp/kubeconfig-probe
  else
    echo "WARNING: kubectl is not on the jenkins user's PATH; install it in /usr/local/bin"
  fi
else
  container="$(docker ps --format '{{.Names}} {{.Image}}' | awk '$2 ~ /jenkins/ {print $1; exit}')"
  if [ -n "$container" ]; then
    echo "Jenkins runs in the Docker container '$container'"
    # The container must join Minikube's network to reach the API server.
    docker network connect minikube "$container" 2>/dev/null || true
    docker cp "$(command -v kubectl)" "$container":/usr/local/bin/kubectl
    docker cp "$KUBECONFIG_OUT" "$container":/tmp/kubeconfig-probe
    docker exec -u root "$container" chmod 0644 /tmp/kubeconfig-probe
    docker exec "$container" kubectl --kubeconfig /tmp/kubeconfig-probe get nodes && jenkins_ok=yes
    docker exec -u root "$container" rm -f /tmp/kubeconfig-probe
  else
    echo "Jenkins was not found on this VM: check skipped"
  fi
fi

ready_msg="Cluster ready."
[ "$jenkins_ok" = no ] || ready_msg="Cluster ready. Jenkins can reach it."
cat <<EOF

$ready_msg

Next, in Jenkins:
  1. Manage Jenkins > Credentials > Add credentials:
     kind "Secret file", file $KUBECONFIG_OUT, ID "kubeconfig".
     Then delete $KUBECONFIG_OUT from the VM.
  2. Add this stage after 'Push Images' in the Jenkinsfile:

     stage('Deploy') {
         steps {
             withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                 sh 'bash k8s/deploy.sh'
             }
         }
     }

After each VM restart, run "minikube start" before running the pipeline.
EOF
