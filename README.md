# Cortex CRM
Python 3.14+, Django 6, PostgreSQL only. Bootstrap, Font Awesome and Chart.js load from CDNs.

## Windows PowerShell setup
1. Create database `cortex_crm` in pgAdmin: `CREATE DATABASE cortex_crm;`
2. Open this folder in VS Code.
3. `py -3.14 -m venv venv`
4. `./venv/Scripts/python.exe -m pip install -r requirements.txt`
5. `Copy-Item .env.example .env` and edit DB_PASSWORD and SECRET_KEY.
6. `./venv/Scripts/python.exe manage.py makemigrations dashboard employees customers leads tasks sales followups notifications`
7. `./venv/Scripts/python.exe manage.py migrate`
8. `./venv/Scripts/python.exe manage.py createsuperuser`
9. Optional: `./venv/Scripts/python.exe manage.py seed_demo`
10. `./venv/Scripts/python.exe manage.py runserver`
11. Open http://127.0.0.1:8000/ and log in.

## Accounts and roles
Superuser creates accounts in Django admin, assigns one role group, then creates an employee profile linked to the user. Non-superusers should not be given Django staff access unless explicitly intended; Django admin permissions are separate from CRM roles. Manager sees all operational records, not department-scoped teams. Sales executives see assigned records; employees can update assigned tasks and follow-ups. Password reset defaults to console email; configure SMTP for actual delivery.

## Limitations
This is an untested development implementation, not production certified. Python syntax checks only; no live Django/PostgreSQL execution in the build environment. Migrations are generated during setup. No file upload feature, scheduled notification worker, dark theme, or payment processing. Reports include revenue totals, lead status distribution, customer growth and revenue by employee; sales date filters apply to sales totals and employee revenue only. Applications share generic CRUD views in dashboard. Review permissions, audit logging, email, accessibility, backups, HTTPS and tests before deployment. Do not use demo data in production.
