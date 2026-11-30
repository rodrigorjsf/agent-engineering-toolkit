#!/bin/bash

FILE_PATH="${1:-}"

if [[ -z "$FILE_PATH" ]]; then
  echo "No file path provided" >&2
  exit 0
fi

if [[ ! -f "$FILE_PATH" ]]; then
  echo "File not found: $FILE_PATH" >&2
  exit 0
fi

echo "Validated: $FILE_PATH"
exit 0
