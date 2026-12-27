#!/usr/bin/env bash
# Faz upload de um Lambda Layer zipado para o bucket de deployment do stage.
# Uso: scripts/upload-layer.sh <nome> <stage>
#   <nome>: identificador do layer (ex: base-db, image, ai, payments)
#   <stage>: dev | prod (default: dev)
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ $# -lt 1 ]]; then
  echo "Uso: $0 <nome-do-layer> [stage]" >&2
  exit 1
fi

NAME="$1"
STAGE="${2:-dev}"
HASH_FILE=".layers/${NAME}-hash.txt"

if [[ ! -f "$HASH_FILE" ]]; then
  echo "::error::$HASH_FILE não existe. Rode scripts/build-layer.sh $NAME antes." >&2
  exit 1
fi

HASH=$(cat "$HASH_FILE")
ZIP_PATH=".layers/${NAME}-${HASH}.zip"
BUCKET="auropost-deployments-${STAGE}-sa-east-1"
S3_KEY="layers/${STAGE}/${NAME}-${HASH}.zip"

aws s3 cp "$ZIP_PATH" "s3://${BUCKET}/${S3_KEY}"
echo "Uploaded s3://${BUCKET}/${S3_KEY}"
