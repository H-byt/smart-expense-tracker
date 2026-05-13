# 💰 Smart Expense Tracker

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=flat-square&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite)
![Chart.js](https://img.shields.io/badge/Chart.js-4.0-FF6384?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

A full-featured **Smart Expense Tracker** web app built with Python Flask, SQLite, Chart.js, and a modern dark-themed UI. Track your spending, set budgets, and visualize monthly reports.

---

## ✨ Features

| Module | Features |
|---|---|
| 🔐 Authentication | Register / Login / Logout with hashed passwords |
| 📊 Dashboard | Monthly total, today's spend, daily trend chart, category pie chart |
| 💸 Expenses | Add, Edit, Delete, Filter by month & category |
| 🎯 Budget | Set per-category monthly limits, over-budget alerts |
| 📈 Reports | Annual bar chart, category breakdown, monthly averages |

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | SQLite |
| Frontend | HTML5, CSS3, Jinja2 |
| Charts | Chart.js 4.0 |
| Icons | Tabler Icons |
| Font | Plus Jakarta Sans |

---

## 🚀 Getting Started

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/smart-expense-tracker.git
cd smart-expense-tracker
```

**2. Install dependencies**
```bash
pip install flask
```

**3. Run the app**
```bash
python app.py
```

**4. Open browser**
```
http://127.0.0.1:5000
```

---

## 🔑 Default Login

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

Or register your own account from the login page.

---

## 📁 Project Structure

```
expense_tracker/
├── app.py                  ← Flask backend + all routes
├── requirements.txt
├── expenses.db             ← SQLite database (auto-created)
├── static/
│   ├── css/style.css       ← Dark theme styling
│   └── js/main.js
└── templates/
    ├── base.html           ← Sidebar layout
    ├── login.html
    ├── register.html
    ├── dashboard.html      ← Charts + summary
    ├── expenses.html       ← Expenses list + filter
    ├── expense_form.html   ← Add / Edit form
    ├── reports.html        ← Annual reports
    └── budget.html         ← Budget tracker
```

---

## 📚 What I Learned

- Flask routing, sessions, and authentication
- SQLite CRUD with Python
- Data aggregation with SQL (GROUP BY, SUM, strftime)
- Dynamic charts with **Chart.js**
- Building responsive dark UI with HTML & CSS

---

> Built with ❤️ as a B.Tech project
