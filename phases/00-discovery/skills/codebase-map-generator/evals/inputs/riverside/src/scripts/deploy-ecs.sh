#!/usr/bin/env bash
# Builds and pushes images for the given services and forces a new ECS deployment.
set -euo pipefail
for svc in "$@"; do
  docker build -t "riverside-$svc" -f "apps/$svc/Dockerfile" .
  aws ecs update-service --cluster riverside --service "$svc" --force-new-deployment
done
