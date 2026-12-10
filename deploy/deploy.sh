#!/bin/sh
# Deploy an existing configured environment. Secrets and database are provisioned separately.
set -eu
cd "$(dirname "$0")/.."
project=wenwen-studio-prod
region=asia-east1
image="$region-docker.pkg.dev/$project/wenwen/web:$(git rev-parse --short HEAD)-$(date +%s)"
gcloud builds submit --project="$project" --tag="$image" --quiet
gcloud run deploy wenwen --project="$project" --region="$region" \
  --image="$image" \
  --service-account="wenwen-runtime@$project.iam.gserviceaccount.com" \
  --add-cloudsql-instances="$project:$region:wenwen-db" \
  --set-secrets='/secrets/auth/config.json=wenwen-auth:1,DATABASE_URL=wenwen-database:1' \
  --set-env-vars='PUBLIC_ORIGIN=https://wenwen-455767025864.asia-east1.run.app,STUDIO_AUTH_FILE=/secrets/auth/config.json,PUBLIC_ORIGIN_ALIASES=https://wenwen-gafkspgggq-de.a.run.app' \
  --cpu=1 --memory=512Mi --concurrency=8 --min=0 --max=1 --timeout=60 \
  --allow-unauthenticated --quiet
