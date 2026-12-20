#!/usr/bin/env bash
# End-to-end check of the gateway -> user service -> database chain.
# Usage: ./smoke-test.sh [gateway-api-url]
# Default: http://127.0.0.1:8000/api

G="${1:-http://127.0.0.1:8000/api}"
EMAIL="smoke$RANDOM$RANDOM@test.com"
FAILED=0

# check <name> <expected status> <actual status>
check() {
  if [ "$2" = "$3" ]; then
    echo "PASS  $1 ($3)"
  else
    echo "FAIL  $1 (expected $2, got $3)"
    FAILED=1
  fi
}

# call <method> <path> [json body]  -> sets STATUS and BODY
call() {
  local out
  out=$(curl -s -m 15 -w '\n%{http_code}' -X "$1" "$G$2" \
    -H 'Content-Type: application/json' ${3:+-d "$3"})
  STATUS="${out##*$'\n'}"
  BODY="${out%$'\n'*}"
}

echo "Testing $G"

call POST /signup "{\"Email\":\"$EMAIL\",\"Password\":\"secret123\",\"DisplayName\":\"Smoke\"}"
check "signup" 200 "$STATUS"
USER_ID=$(echo "$BODY" | sed -nE 's/.*"user_?[iI][dD]":([0-9]+).*/\1/p')
if [ -z "$USER_ID" ]; then
  echo "FAIL  could not read userID from signup response: $BODY"
  exit 1
fi

call POST /signup "{\"Email\":\"$EMAIL\",\"Password\":\"secret123\",\"DisplayName\":\"Smoke\"}"
check "duplicate signup is rejected" 409 "$STATUS"

call POST /login "{\"Email\":\"$EMAIL\",\"Password\":\"wrongpass1\"}"
check "login with wrong password" 401 "$STATUS"

call POST /login "{\"Email\":\"$EMAIL\",\"Password\":\"secret123\"}"
check "login with right password" 200 "$STATUS"

EVENT='"Title":"Smoke Event","Date":"2026-12-01","Time":"18:00","ZipCode":"11111","Capacity":20,"Description":"test"'

call POST "/events/$USER_ID" "{$EVENT,\"Password\":\"wrong\"}"
check "event with wrong password is rejected (re-auth)" 401 "$STATUS"

call POST "/events/$USER_ID" "{$EVENT,\"Password\":\"secret123\"}"
check "event with right password is created (re-auth)" 200 "$STATUS"

call POST "/events/999999" "{$EVENT,\"Password\":\"secret123\"}"
check "event for unknown user" 404 "$STATUS"

call GET "/profiles/$USER_ID"
check "get profile" 200 "$STATUS"

call PUT "/profiles/$USER_ID" '{"DisplayName":"Renamed","Introduction":"bio"}'
check "update profile" 200 "$STATUS"

call POST /change-password "{\"Email\":\"$EMAIL\",\"OldPassword\":\"bad\",\"NewPassword\":\"newsecret1\"}"
check "change password with wrong old password" 400 "$STATUS"

call POST /change-password "{\"Email\":\"$EMAIL\",\"OldPassword\":\"secret123\",\"NewPassword\":\"newsecret1\"}"
check "change password" 200 "$STATUS"

call POST /login "{\"Email\":\"$EMAIL\",\"Password\":\"newsecret1\"}"
check "login with new password" 200 "$STATUS"

CORS=$(curl -s -m 15 -i -X OPTIONS "$G/login" -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" | grep -ci 'access-control-allow-origin')
check "CORS allows browser calls" 1 "$CORS"

echo
if [ "$FAILED" = 0 ]; then echo "All checks passed."; else echo "Some checks FAILED."; fi
exit $FAILED
