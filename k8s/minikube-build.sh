#!/usr/bin/env bash
# Build both service images directly inside Minikube (no Docker Hub needed).
# Tags match the defaults in k8s/kustomization.yaml and k8s/deploy.sh.
set -euo pipefail

cd "$(dirname "$0")/.."
TAG="${IMAGE_TAG:-local}"

minikube image build -t "smart-transit/booking-service:${TAG}" booking-service
minikube image build -t "smart-transit/validation-service:${TAG}" validation-service
minikube image ls | grep smart-transit
