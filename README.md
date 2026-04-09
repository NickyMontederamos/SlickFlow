# ⚡ SlickFlow — Business Workflow Management System

![Python](https://img.shields.io/badge/Python-Flask-blue?style=flat-square&logo=python)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey?style=flat-square&logo=sqlite)
![Frontend](https://img.shields.io/badge/Frontend-HTML%2FCSS%2FJS-orange?style=flat-square)
![Charts](https://img.shields.io/badge/Charts-Chart.js-red?style=flat-square)
![API](https://img.shields.io/badge/API-REST%20JSON-green?style=flat-square)

> A full-stack Business Process & Workflow Management System built as a portfolio project by **Nicole Dominique Montederamos** | [slicklab.digital](http://slicklab.digital)

---

## 🎯 Project Overview

SlickFlow is an enterprise-style workflow management system that mirrors tools used in Accenture's Packaged App Development projects (like ServiceNow, Jira, and SAP). It features role-based access, real-time dashboards with charts, task tracking, CSV exports, and a REST API.

---

## ✨ Features

- 🔐 **Role-Based Login** — Admin, Manager, Employee access levels
- 🔄 **Workflow Management** — Create, assign, and track business processes
- ✅ **Task Tracking** — Priority, due dates, status updates per workflow
- 📊 **Live Dashboard** — Real-time charts using Chart.js
- 📄 **Reports & CSV Export** — Exportable task reports
- 🌐 **REST API** — JSON endpoints for tasks, workflows, and stats
- 👥 **User Management** — Admin can create and manage users
- 🚨 **Overdue Detection** — Highlights tasks past their due date

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python (Flask) |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite (SQL with JOINs) |
| Charts | Chart.js |
| API | REST JSON endpoints |
| Automation | PowerShell report scripts |

---

## 🔑 Demo Accounts

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Manager | `manager1` | `pass123` |
| Employee | `employee1` | `pass123` |

---

## 🚀 How to Run

```bash
git clone https://github.com/NickyMontederamos/SlickFlow.git
cd SlickFlow
pip install flask
python app.py
# Open http://localhost:5000
```

---

## 🌐 REST API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/tasks` | GET | All tasks as JSON |
| `/api/workflows` | GET | All workflows as JSON |
| `/api/stats` | GET | Summary stats as JSON |

---

## 📁 Project Structure

```
SlickFlow/
├── app.py                  # Main Flask app + routes
├── database/
│   └── db.py               # DB setup + seed data
├── templates/
│   ├── base.html           # Sidebar layout
│   ├── login.html          # Auth page
│   ├── dashboard.html      # Stats + charts
│   ├── workflows.html      # Workflow cards
│   ├── view_workflow.html  # Tasks per workflow
│   ├── tasks.html          # All tasks view
│   ├── reports.html        # Chart reports + export
│   └── users.html          # User management
├── static/
│   ├── css/style.css       # Dark theme UI
│   └── js/main.js          # Frontend JS
└── README.md
```

---

## 👩‍💻 Author

**Nicole Dominique Montederamos**
- GitHub: [@NickyMontederamos](https://github.com/NickyMontederamos)
- LinkedIn: [ndmontederamos](https://linkedin.com/in/ndmontederamos)
- Website: [slicklab.digital](http://slicklab.digital)

---

*Built as a pre-employment portfolio project before joining Accenture as a Packaged App Development Associate — May 2026.*
