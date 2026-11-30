#!/bin/bash

find . -maxdepth 3 \( -name package.json -o -name pyproject.toml -o -name go.mod -o -name Cargo.toml \) -not -path "*/node_modules/*"
ls .github/workflows 2>/dev/null
exit 0
