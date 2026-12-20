#!/usr/bin/env bash
# Runs on the server after the CI workflow has copied the repository to
# ~/localgather. Safe to run repeatedly. It never deletes the database volume,
# the .env file or the Python virtualenv.
set -euo pipefail

APP_DIR="$HOME/localgather"
cd "$APP_DIR"

if [ ! -f .env ]; then
  echo "Missing $APP_DIR/.env (needs POSTGRES_PASSWORD)." >&2
  exit 1
fi

# 1. Back up both Postgres databases before anything changes (keeps the last 5).
mkdir -p "$HOME/backups"
if docker ps --format '{{.Names}}' | grep -qx localgather-db-1; then
  stamp=$(date +%Y%m%d-%H%M%S)
  docker exec localgather-db-1 pg_dumpall -U postgres > "$HOME/backups/pg-$stamp.sql"
  ls -1t "$HOME"/backups/pg-*.sql | tail -n +6 | xargs -r rm --
fi

# 2. The first compose setup started the frontend with plain "docker run".
#    Remove that old container (it holds no data) so compose can own port 8080.
if docker ps -a --format '{{.Names}}' | grep -qx frontend; then
  docker rm -f frontend
fi

# 3. Build and start the database, user service, community service and frontend.
docker compose up -d --build --remove-orphans

# 4. Gateway: Python dependencies, then restart it from the repository root.
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install --quiet -r gateway/requirements.txt
sudo install -m 644 deploy/gateway.service /etc/systemd/system/gateway.service
sudo systemctl daemon-reload
sudo systemctl enable gateway.service >/dev/null 2>&1
sudo systemctl restart gateway.service

# 5. Events and RSVPs live in SQLite. Never overwrite the server's data, but if the
#    file is missing or empty (a fresh server) start it from the copy in the repo.
if [ -f "$HOME/sqlite.seed.db" ]; then
  if [ ! -s data/sqlite.db ] || [ "$(stat -c %s data/sqlite.db)" -lt 4096 ]; then
    cp "$HOME/sqlite.seed.db" data/sqlite.db
    sudo systemctl restart gateway.service
    echo "Seeded data/sqlite.db from the repository copy."
  fi
fi

# 6. Wait for the site and the gateway to answer; fail the deploy if they do not.
for i in $(seq 1 30); do
  if curl -fsS -o /dev/null http://localhost:8080/ \
     && curl -fsS -o /dev/null http://172.17.0.1:8000/openapi.json; then
    echo "Deployed: frontend and gateway are up."
    docker compose ps
    exit 0
  fi
  sleep 2
done
echo "Deploy health check failed." >&2
docker compose ps >&2
sudo journalctl -u gateway.service -n 30 --no-pager >&2 || true
exit 1
