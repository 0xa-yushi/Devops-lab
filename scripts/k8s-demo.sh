#!/usr/bin/env bash
# Phase 4 demo: deploy, scale, rolling update, rollback
set -euo pipefail
NS=taskmanager
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml -f k8s/secret.yaml -f k8s/pvc.yaml -f k8s/rbac.yaml
kubectl apply -f k8s/postgres.yaml
kubectl -n $NS rollout status deploy/postgres
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/hpa.yaml
kubectl -n $NS rollout status deploy/taskmanager

echo "== SCALING =="
kubectl -n $NS scale deploy/taskmanager --replicas=4 && kubectl -n $NS get pods

echo "== ROLLING UPDATE =="
kubectl -n $NS set image deploy/taskmanager web=${NEW_IMAGE:-YOUR_DOCKERHUB_USER/taskmanager:2}
kubectl -n $NS rollout status deploy/taskmanager
kubectl -n $NS rollout history deploy/taskmanager

echo "== ROLLBACK =="
kubectl -n $NS rollout undo deploy/taskmanager
kubectl -n $NS rollout status deploy/taskmanager
