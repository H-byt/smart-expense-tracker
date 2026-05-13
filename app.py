from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
from datetime import date, datetime
import calendar

app = Flask(__name__)
app.secret_key = "expense_secret_2024"

DB = "expenses.db"

CATEGORIES = ["Food", "Transport", "Shopping", "Entertainment", "Health",
              "Education", "Utilities", "Rent", "Travel", "Other"]

CAT_ICONS = {
    "Food": "🍔", "Transport": "🚗", "Shopping": "🛍️",
    "Entertainment": "🎬", "Health": "💊", "Education": "📚",
    "Utilities": "💡", "Rent": "🏠", "Travel": "✈️", "Other": "📦"
}

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL,
        note TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        month TEXT NOT NULL,
        UNIQUE(user_id, category, month)
    )""")
    pw = hashlib.sha256("admin123".encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", ("admin", pw))
    conn.commit()
    conn.close()

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def get_user_id():
    return session.get("user_id")

# ── AUTH ──────────────────────────────────────────────
@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        u = request.form["username"]
        p = hashlib.sha256(request.form["password"].encode()).hexdigest()
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p)).fetchone()
        conn.close()
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "error")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = hashlib.sha256(request.form["password"].encode()).hexdigest()
        conn = get_db()
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (u, p))
            conn.commit()
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already exists!", "error")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ── DASHBOARD ─────────────────────────────────────────
@app.route("/dashboard")
@login_required
def dashboard():
    uid = get_user_id()
    today = date.today()
    month_str = today.strftime("%Y-%m")

    conn = get_db()

    # This month total
    month_total = conn.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=? AND date LIKE ?",
        (uid, f"{month_str}%")
    ).fetchone()[0]

    # Today total
    today_total = conn.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=? AND date=?",
        (uid, today.isoformat())
    ).fetchone()[0]

    # Category breakdown this month
    cat_data = conn.execute("""
        SELECT category, SUM(amount) as total FROM expenses
        WHERE user_id=? AND date LIKE ?
        GROUP BY category ORDER BY total DESC
    """, (uid, f"{month_str}%")).fetchall()

    # Recent 5 expenses
    recent = conn.execute("""
        SELECT * FROM expenses WHERE user_id=? ORDER BY date DESC, id DESC LIMIT 5
    """, (uid,)).fetchall()

    # Daily trend this month (last 7 days)
    daily = conn.execute("""
        SELECT date, SUM(amount) as total FROM expenses
        WHERE user_id=? AND date LIKE ?
        GROUP BY date ORDER BY date DESC LIMIT 7
    """, (uid, f"{month_str}%")).fetchall()

    # Total all time
    all_time = conn.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=?", (uid,)
    ).fetchone()[0]

    conn.close()

    daily_labels = [r["date"] for r in reversed(daily)]
    daily_values = [r["total"] for r in reversed(daily)]

    return render_template("dashboard.html",
        month_total=round(month_total, 2),
        today_total=round(today_total, 2),
        all_time=round(all_time, 2),
        cat_data=cat_data,
        recent=recent,
        daily_labels=daily_labels,
        daily_values=daily_values,
        month_name=today.strftime("%B %Y"),
        cat_icons=CAT_ICONS
    )

# ── EXPENSES ──────────────────────────────────────────
@app.route("/expenses")
@login_required
def expenses():
    uid = get_user_id()
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    category = request.args.get("category", "")
    conn = get_db()
    query = "SELECT * FROM expenses WHERE user_id=? AND date LIKE ?"
    params = [uid, f"{month}%"]
    if category:
        query += " AND category=?"
        params.append(category)
    query += " ORDER BY date DESC, id DESC"
    rows = conn.execute(query, params).fetchall()
    total = sum(r["amount"] for r in rows)
    conn.close()
    return render_template("expenses.html", expenses=rows, total=round(total,2),
                           month=month, category=category,
                           categories=CATEGORIES, cat_icons=CAT_ICONS)

@app.route("/expenses/add", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        uid = get_user_id()
        data = (uid, request.form["title"], float(request.form["amount"]),
                request.form["category"], request.form["date"],
                request.form.get("note", ""))
        conn = get_db()
        conn.execute("INSERT INTO expenses (user_id,title,amount,category,date,note) VALUES (?,?,?,?,?,?)", data)
        conn.commit()
        conn.close()
        flash("Expense added!", "success")
        return redirect(url_for("expenses"))
    return render_template("expense_form.html", expense=None,
                           categories=CATEGORIES, today=date.today().isoformat())

@app.route("/expenses/edit/<int:eid>", methods=["GET", "POST"])
@login_required
def edit_expense(eid):
    uid = get_user_id()
    conn = get_db()
    expense = conn.execute("SELECT * FROM expenses WHERE id=? AND user_id=?", (eid, uid)).fetchone()
    if request.method == "POST":
        data = (request.form["title"], float(request.form["amount"]),
                request.form["category"], request.form["date"],
                request.form.get("note", ""), eid)
        conn.execute("UPDATE expenses SET title=?,amount=?,category=?,date=?,note=? WHERE id=?", data)
        conn.commit()
        conn.close()
        flash("Expense updated!", "success")
        return redirect(url_for("expenses"))
    conn.close()
    return render_template("expense_form.html", expense=expense,
                           categories=CATEGORIES, today=date.today().isoformat())

@app.route("/expenses/delete/<int:eid>")
@login_required
def delete_expense(eid):
    uid = get_user_id()
    conn = get_db()
    conn.execute("DELETE FROM expenses WHERE id=? AND user_id=?", (eid, uid))
    conn.commit()
    conn.close()
    flash("Expense deleted.", "success")
    return redirect(url_for("expenses"))

# ── REPORTS ───────────────────────────────────────────
@app.route("/reports")
@login_required
def reports():
    uid = get_user_id()
    year = request.args.get("year", str(date.today().year))
    conn = get_db()

    # Monthly totals for the year
    monthly = conn.execute("""
        SELECT strftime('%m', date) as month, SUM(amount) as total
        FROM expenses WHERE user_id=? AND date LIKE ?
        GROUP BY month ORDER BY month
    """, (uid, f"{year}%")).fetchall()

    # Category totals for the year
    cat_year = conn.execute("""
        SELECT category, SUM(amount) as total FROM expenses
        WHERE user_id=? AND date LIKE ?
        GROUP BY category ORDER BY total DESC
    """, (uid, f"{year}%")).fetchall()

    # Build full 12-month array
    monthly_map = {r["month"]: r["total"] for r in monthly}
    monthly_labels = [calendar.month_abbr[i] for i in range(1, 13)]
    monthly_values = [round(monthly_map.get(f"{i:02d}", 0), 2) for i in range(1, 13)]

    yearly_total = sum(monthly_values)

    conn.close()
    return render_template("reports.html",
        monthly_labels=monthly_labels,
        monthly_values=monthly_values,
        cat_year=cat_year,
        yearly_total=round(yearly_total, 2),
        year=year,
        cat_icons=CAT_ICONS
    )

# ── BUDGET ────────────────────────────────────────────
@app.route("/budget", methods=["GET", "POST"])
@login_required
def budget():
    uid = get_user_id()
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    conn = get_db()

    if request.method == "POST":
        month = request.form["month"]
        for cat in CATEGORIES:
            amt = request.form.get(f"budget_{cat}", "0")
            try:
                amt = float(amt)
                if amt > 0:
                    conn.execute("""INSERT INTO budgets (user_id,category,amount,month)
                        VALUES (?,?,?,?) ON CONFLICT(user_id,category,month)
                        DO UPDATE SET amount=excluded.amount""",
                        (uid, cat, amt, month))
            except:
                pass
        conn.commit()
        flash("Budget saved!", "success")

    budgets = conn.execute(
        "SELECT category, amount FROM budgets WHERE user_id=? AND month=?", (uid, month)
    ).fetchall()
    budget_map = {b["category"]: b["amount"] for b in budgets}

    spent = conn.execute("""
        SELECT category, SUM(amount) as total FROM expenses
        WHERE user_id=? AND date LIKE ?
        GROUP BY category
    """, (uid, f"{month}%")).fetchall()
    spent_map = {s["category"]: s["total"] for s in spent}

    conn.close()

    budget_data = []
    for cat in CATEGORIES:
        b = budget_map.get(cat, 0)
        s = spent_map.get(cat, 0)
        pct = round(s / b * 100) if b > 0 else 0
        budget_data.append({
            "category": cat, "icon": CAT_ICONS[cat],
            "budget": b, "spent": round(s, 2), "pct": min(pct, 100),
            "over": s > b and b > 0
        })

    return render_template("budget.html", budget_data=budget_data,
                           month=month, categories=CATEGORIES)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
