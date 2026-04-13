# गाव DMS — Village Digital Document Management System

A Django + MySQL web application to manage documents for 2200+ villagers.
Supports **Online** (server) and **Offline** (local PC) access modes.
---

## ⚡ Quick Start

### 1. Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### 2. Create & activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure MySQL
```bash
# Run the setup SQL script (as MySQL root):
mysql -u root -p < setup_mysql.sql
```

Then copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
# Edit .env: set DB_PASSWORD and generate a new SECRET_KEY
```

### 5. Run Django migrations
```bash
python manage.py makemigrations accounts families documents
python manage.py migrate
```

### 6. Seed demo data
```bash
python manage.py seed_data
```

### 7. Start the development server
```bash
python manage.py runserver
```

Visit → http://127.0.0.1:8000/accounts/login/

---

## 🔑 Default Login Credentials (after seed_data)

| Username       | Password     | Role           |
|----------------|--------------|----------------|
| admin          | Admin@123    | Superuser      |
| talathi        | Talathi@123  | Talathi        |
| ramesh_rodkar  | Family@123   | Family Head    |
| suresh_patil   | Family@123   | Family Head    |
| anil_shinde    | Family@123   | Family Head    |

---

## 🏗️ Project Structure

```
gaav_dms/
├── config/
│   ├── settings.py       Django settings (Auth, Media, MySQL)
│   ├── urls.py           Main URL routing
│   └── wsgi.py
├── accounts/
│   ├── models.py         CustomUser (Admin / Talathi / FamilyHead roles)
│   ├── views.py          Login, Dashboard, Approve Users
│   ├── forms.py          Login, Register, UserEdit forms
│   ├── urls.py
│   ├── admin.py
│   └── management/commands/seed_data.py
├── families/
│   ├── models.py         Family + FamilyMember
│   ├── views.py          List, Detail, Create, Edit, Delete
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── documents/
│   ├── models.py         DocumentCategory + Document (upload, verify, download)
│   ├── views.py          List, Upload, Download, Verify, Delete
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── templates/
│   ├── base/base.html    Sidebar layout (Bootstrap 5)
│   ├── accounts/         login, register, dashboard, user_list, profile
│   ├── families/         family_list, detail, form, member_form
│   └── documents/        list, upload, detail, verify, category
├── static/               CSS / JS / images
├── media/                Uploaded files
├── setup_mysql.sql       MySQL DB + user setup script
├── .env.example          Environment variables template
└── requirements.txt
```

---

## 🔐 Role-Based Access Control

| Feature                  | Admin | Talathi | Family Head |
|--------------------------|:-----:|:-------:|:-----------:|
| View all families        | ✅    | ✅      | ❌ (own only)|
| Create / edit family     | ✅    | ✅      | ❌          |
| Delete family            | ✅    | ❌      | ❌          |
| Add / edit members       | ✅    | ✅      | ❌          |
| Upload documents         | ✅    | ✅      | ✅ (own)    |
| Download documents       | ✅    | ✅      | ✅ (own)    |
| Verify / reject docs     | ✅    | ✅      | ❌          |
| Delete documents         | ✅    | ❌      | ❌          |
| Approve users            | ✅    | ❌      | ❌          |
| Manage categories        | ✅    | ❌      | ❌          |
| Django Admin panel       | ✅    | ❌      | ❌          |

---

## 📁 Online vs Offline Access

| Mode    | How                                   |
|---------|---------------------------------------|
| Online  | Django dev server / production server |
| Offline | Run `python manage.py runserver` locally; SQLite can replace MySQL for pure-offline setups |

---

## 🛠️ Useful Commands

```bash
# Create a new superuser manually
python manage.py createsuperuser

# Collect static files (production)
python manage.py collectstatic

# Reset & re-seed (dev only)
python manage.py flush --no-input && python manage.py seed_data
```


