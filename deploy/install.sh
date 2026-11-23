#!/usr/bin/env bash
# First install on a fresh Oracle Cloud Ubuntu 24.04 server. Run as the user "ubuntu":
#   git clone https://github.com/asimzhanovvv/gym-booking-system.git ~/gym-booking-system
#   bash ~/gym-booking-system/deploy/install.sh
# (if manage.py is inside a gym_django folder in your repo, the script finds it itself)
set -e
APP="$(cd "$(dirname "$0")/.." && pwd)"          # folder with manage.py
VENV="$HOME/venv-gym"
sudo apt update
sudo apt install -y python3-venv python3-pip nginx certbot python3-certbot-nginx sqlite3
# Oracle Ubuntu images block ports with iptables even when the Cloud firewall allows them
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 80 -j ACCEPT
sudo iptables -I INPUT 6 -m state --state NEW -p tcp --dport 443 -j ACCEPT
sudo netfilter-persistent save || true
python3 -m venv $VENV
$VENV/bin/pip install -r $APP/requirements.txt
if [ ! -f $APP/.env ]; then
  cp $APP/deploy/.env.example $APP/.env
  KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
  sed -i "s|put-a-long-random-string-here|$KEY|" $APP/.env
  echo ">>> Edit $APP/.env (domain), then run this script again."; exit 0
fi
cd $APP
$VENV/bin/python manage.py migrate
$VENV/bin/python manage.py collectstatic --noinput
[ -f .seeded ] || { $VENV/bin/python manage.py seed && $VENV/bin/python manage.py rebuild_flames && touch .seeded; }
chmod 711 ~ ; sudo chgrp -R www-data staticfiles
sed "s|__APP__|$APP|g; s|__VENV__|$VENV|g" deploy/gym.service | sudo tee /etc/systemd/system/gym.service >/dev/null
sudo systemctl daemon-reload && sudo systemctl enable --now gym
DOMAIN=$(grep '^DJANGO_ALLOWED_HOSTS=' .env | cut -d= -f2 | cut -d, -f1)
sed "s|__APP__|$APP|g; s|quatgym.duckdns.org|$DOMAIN|g" deploy/nginx.conf | sudo tee /etc/nginx/sites-available/gym >/dev/null
sudo ln -sf /etc/nginx/sites-available/gym /etc/nginx/sites-enabled/gym
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
echo ">>> Open http://$DOMAIN . Then HTTPS (needed for the phone app):"
echo "    sudo certbot --nginx --redirect -d $DOMAIN"
echo "    set DJANGO_HTTPS=1 in $APP/.env and run: sudo systemctl restart gym"
# every 15 minutes: attendance of ended classes (Ruslan), every night: database backup
( crontab -l 2>/dev/null | grep -v gym_django ; \
  echo "*/15 * * * * cd $APP && $VENV/bin/python manage.py close_classes >/dev/null 2>&1 # gym_django" ; \
  echo "0 3 * * * cp $APP/db.sqlite3 $APP/db-\$(date +\%a).sqlite3.bak # gym_django" ) | crontab -
