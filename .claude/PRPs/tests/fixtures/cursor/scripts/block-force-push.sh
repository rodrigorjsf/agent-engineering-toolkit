#!/bin/bash

payload="$(cat)"

if echo "$payload" | grep -Eq "git push.*(--force|-f)( |$)"; then
  echo "{\"permission\": \"deny\", \"user_message\": \"Force push is blocked\"}"
  exit 2
fi

echo "{\"permission\": \"allow\"}"
exit 0
