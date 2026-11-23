# Week 13 · Bakhyt · Deploy on the Oracle Cloud free server

Goal: a public HTTPS link for the teacher and for installing the app (PWA) on a phone.

## Frontend and backend: one server
Our frontend is Django templates + CSS + JS, rendered by the same Django backend. So there is ONE deploy:
| Part | Program | Port |
|---|---|---|
| Internet -> HTTPS, static files (css, icons) | nginx | 80 / 443 |
| Django app (pages, logic, API of the forms) | gunicorn, 3 workers, systemd service `gym` | 127.0.0.1:8000 |
| Database | SQLite file `db.sqlite3` + nightly copy | - |
| Timers | cron: `close_classes` every 15 min, backup at 03:00 | - |

## Files
| File | What |
|---|---|
| `requirements.txt` | Django 5.2+, gunicorn |
| `deploy/install.sh` | first install on Ubuntu 24.04: packages, opens ports 80/443 in iptables (Oracle images block them), venv, `.env` with a random secret key, migrate, collectstatic, demo data, systemd, nginx, cron |
| `deploy/update.sh` | after new commits: git pull, pip, migrate, collectstatic, restart |
| `deploy/gym.service` | systemd: starts gunicorn, restarts after a crash or reboot |
| `deploy/nginx.conf` | nginx site: /static/ from disk, the rest to gunicorn |
| `deploy/.env.example` | settings of the server. The real `.env` is in .gitignore: the secret key and the AI key never go to GitHub |
| `gym/settings.py` | reads `.env`: DJANGO_SECRET_KEY, DJANGO_DEBUG, DJANGO_ALLOWED_HOSTS, DJANGO_CSRF_TRUSTED_ORIGINS, DJANGO_HTTPS (secure cookies, HTTPS redirect, HSTS). Without `.env` the project runs locally like before (run.bat) |

## Steps
1. Oracle Cloud -> Compute -> Instance, image **Ubuntu 24.04**, shape Always Free (Ampere A1 or E2.1.Micro). Download the SSH key.
2. Networking -> the subnet's Security List -> Ingress rules: TCP 80 and 443 from 0.0.0.0/0.
3. Free domain: duckdns.org -> e.g. `quatgym.duckdns.org` -> the public IP of the server.
4. `ssh ubuntu@IP`, then:
   ```
   git clone https://github.com/asimzhanovvv/gym-booking-system.git ~/gym-booking-system
   bash ~/gym-booking-system/deploy/install.sh        # 1st run makes .env and stops
   nano ~/gym-booking-system/.env                      # domain in DJANGO_ALLOWED_HOSTS and CSRF origins
   bash ~/gym-booking-system/deploy/install.sh        # 2nd run installs everything
   sudo certbot --nginx --redirect -d quatgym.duckdns.org
   # .env: DJANGO_HTTPS=1, then
   sudo systemctl restart gym
   ```
   (If the repo has `gym_django/` inside, use `~/gym-booking-system/gym_django/deploy/install.sh`; the scripts find manage.py themselves.)
5. Check: `https://quatgym.duckdns.org`, `systemctl status gym`, `python manage.py check --deploy` (only 2 warnings about HSTS preload and subdomains: not needed for a DuckDNS subdomain).
6. AI coach (optional): add `ANTHROPIC_API_KEY=...` to `.env`, `sudo systemctl restart gym`.

## Security on the server
DEBUG off, secret key only on the server, HTTPS with Let's Encrypt, secure cookies, HSTS, the brute force limit (FR-22) works behind nginx because the real IP comes in `X-Forwarded-For`.
