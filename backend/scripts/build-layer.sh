#!/usr/bin/env bash
# Constrói um Lambda Layer a partir de requirements-<nome>.txt.
# Uso: scripts/build-layer.sh <nome>
#   <nome>: identificador do layer (ex: base-db, base-no-db, image, ai, payments)
#
# Produz:
#   .layers/<nome>-<hash>.zip  — artefato pronto pro upload
#   .layers/<nome>-hash.txt    — hash atual (lido pelo CloudFormation)
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ $# -lt 1 ]]; then
  echo "Uso: $0 <nome-do-layer>" >&2
  exit 1
fi

NAME="$1"
REQUIREMENTS_FILE="requirements-${NAME}.txt"

if [[ ! -f "$REQUIREMENTS_FILE" ]]; then
  echo "::error::$REQUIREMENTS_FILE não existe." >&2
  exit 1
fi

LAYER_DIR=".layers/${NAME}"
HASH_FILE=".layers/${NAME}-hash.txt"

HASH=$(cat "$REQUIREMENTS_FILE" constraints.txt | sha256sum | cut -c1-12)
ZIP_PATH=".layers/${NAME}-${HASH}.zip"

mkdir -p .layers
echo -n "$HASH" > "$HASH_FILE"

rm -rf "$LAYER_DIR"
mkdir -p "$LAYER_DIR/python"

pip install \
  --platform manylinux2014_x86_64 \
  --platform manylinux_2_28_x86_64 \
  --target "$LAYER_DIR/python" \
  --implementation cp \
  --python-version 3.12 \
  --only-binary=:all: \
  -c constraints.txt \
  -r "$REQUIREMENTS_FILE"

find "$LAYER_DIR/python" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find "$LAYER_DIR/python" -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete 2>/dev/null || true

rm -f "$ZIP_PATH"
cd "$LAYER_DIR"
zip -qr "../${NAME}-${HASH}.zip" python
cd - >/dev/null

echo "Built $ZIP_PATH ($(du -h "$ZIP_PATH" | cut -f1)) — hash=$HASH"
