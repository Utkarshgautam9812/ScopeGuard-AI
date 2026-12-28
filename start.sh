#!/bin/bash
set -e
cd /app/backend
uvicorn main:app --host 127.0.0.1 --port 8000 --no-access-log &
backend=$!
cd /app/frontend
node server.js &
frontend=$!
trap 'kill "$backend" "$frontend" 2>/dev/null || true' TERM INT EXIT
wait -n "$backend" "$frontend"
