@echo off
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
%PY% manage.py migrate
%PY% manage.py seed
echo Test data restored.
pause
