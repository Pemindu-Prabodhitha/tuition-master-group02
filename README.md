# Tuition Master — Online G.C.E. A/L Lesson Platform

**COMP 21034 Python Programming Mini Project | Group 02 (University of Kelaniya)**

Tuition Master is a demo-first tuition directory built for Sri Lankan G.C.E. A/L students (Grade 12–13). Students can watch real YouTube demo lessons across Physical Science, Bio Science, Commerce, Technology, and Arts, compare verified tutor profiles, and connect directly via WhatsApp or phone.

## Tech Stack
- **Backend:** Python 3, Django 4.2, SQLite
- **Frontend:** Bootstrap 5.3, Custom CSS (`Plus Jakarta Sans` + `Inter`), Chart.js 4.4

## Quick Start

```bash
# 1. Activate virtual environment
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# 2. Apply migrations and seed demo data
python manage.py migrate
python manage.py seed_data

# 3. Run development server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## Demo Accounts
| Role | Username | Password |
| :--- | :--- | :--- |
| **Student** | `nimali_student` | `Student@1234` |
| **Teacher** | `kasun_maths` | `Teacher@1234` |
| **Admin** | `admin_uok` | `Admin@1234` |

## Running Tests
```bash
python manage.py test
```
