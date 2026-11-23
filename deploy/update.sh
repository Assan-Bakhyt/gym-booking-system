#!/usr/bin/env bash
# Update the server after new commits on GitHub:  bash ~/gym-booking-system/deploy/update.sh
set -e
APP="$(cd "$(dirname "$0")/.." && pwd)"; VENV="$HOME/venv-gym"
cd "$APP" && git pull
$VENV/bin/pip install -q -r requirements.txt
$VENV/bin/python manage.py migrate
$VENV/bin/python manage.py collectstatic --noinput
sudo systemctl restart gym
echo "updated: $(git log -1 --oneline)"
