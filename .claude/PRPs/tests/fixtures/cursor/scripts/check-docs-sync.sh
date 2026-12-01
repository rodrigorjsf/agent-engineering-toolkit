#!/bin/bash

changed="$(git diff --name-only HEAD -- src 2>/dev/null)"

if [[ -n "$changed" ]] && ! git diff --name-only HEAD -- docs | grep -q .; then
  echo "Source changed without a docs change: $changed" >&2
fi

exit 0
