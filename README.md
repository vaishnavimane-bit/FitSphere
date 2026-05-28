# FitSphere — Gym Membership Management

**Tagline:** Train. Track. Transform.

Stack: **Flask + MySQL + HTML/CSS/JS**

## 🛠 Setup (VS Code, Windows)

### 1. Install MySQL & create the database
Open MySQL Workbench (or CLI) and run:
```
SOURCE database/FitSphereDB.sql;
```
This creates the `FitSphereDB` database with sample data.

### 2. Configure DB credentials
Open `app.py` and update if needed:
```python
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = ""   # your MySQL password
```

### 3. Create virtual environment & install
Open the project folder in VS Code → Terminal:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> If `Flask-MySQLdb` fails on Windows, install the wheel from
> https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
> then `pip install mysqlclient‑<ver>.whl` and re-run requirements.

### 4. Run
```
python app.py
```
Open http://127.0.0.1:5000

## 🔑 Default logins
- **Admin** → username: `admin` · password: `admin123`
- **Sample member** → email: `rahul@fit.com` · password: `1234`

## 📂 Structure
```
FitSphere/
├── app.py
├── requirements.txt
├── database/FitSphereDB.sql
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── img/{hero.jpg, dashboard.jpg}
└── templates/
    ├── base.html, home.html
    ├── login.html, register.html, member_dashboard.html
    ├── admin_login.html, admin_dashboard.html
    ├── members.html, member_form.html
    ├── trainers.html, trainer_form.html
    ├── assignments.html, batches.html
    ├── attendance.html, plans.html, payments.html
```
