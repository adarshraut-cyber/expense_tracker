import os
from dotenv import load_dotenv
from datetime import date
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

import matplotlib
matplotlib.use("Agg")  # Must be set before importing pyplot for web servers
import matplotlib.pyplot as plt

app = Flask(__name__)
load_dotenv()
def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", 4000)),
        ssl_ca=os.path.join(
            os.path.dirname(__file__),
            "isrgrootx1.pem"
        ),
        ssl_verify_cert=True
    )


def get_budget_status(cursor):
    selected_month = date.today().strftime("%Y-%m")
    cursor.execute("SELECT monthly_limit FROM budgets WHERE month_year = %s", (selected_month,))
    budget_row = cursor.fetchone()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM expenses 
        WHERE DATE_FORMAT(expense_date, '%Y-%m') = %s
    """, (selected_month,))
    total_spent = float(cursor.fetchone()[0])

    if not budget_row:
        return {"month": selected_month, "limit": None, "spent": total_spent, "status": "none"}

    limit = float(budget_row[0])
    remaining = limit - total_spent

    if total_spent > limit:
        status = "danger"
        message = f"🚨 ALERT: Exceeded monthly budget by ₹{abs(remaining):.2f}!"
    elif total_spent >= limit * 0.8:
        status = "warning"
        message = f"⚠️ WARNING: Used over 80% of budget. ₹{remaining:.2f} left."
    else:
        status = "safe"
        message = f"✅ Safe: ₹{remaining:.2f} remaining."

    return {
        "month": selected_month,
        "limit": limit,
        "spent": total_spent,
        "status": status,
        "message": message
    }
    
def get_all_budgets_status(cursor):
    # Joins every saved budget with the total expenses for that exact YYYY-MM month
    cursor.execute("""
        SELECT 
            b.month_year,
            b.monthly_limit,
            COALESCE(SUM(e.amount), 0) AS total_spent
        FROM budgets b
        LEFT JOIN expenses e 
            ON b.month_year = DATE_FORMAT(e.expense_date, '%Y-%m')
        GROUP BY b.month_year, b.monthly_limit
        ORDER BY b.month_year DESC
    """)
    rows = cursor.fetchall()

    budget_list = []
    for month_year, limit, spent in rows:
        limit = float(limit)
        spent = float(spent)
        remaining = limit - spent

        if spent > limit:
            status = "danger"
            label = f"🚨 Exceeded by ₹{abs(remaining):.2f}"
        elif spent >= limit * 0.8:
            status = "warning"
            label = f"⚠️ Warning (>80% used, ₹{remaining:.2f} left)"
        else:
            status = "safe"
            label = f"✅ Safe (₹{remaining:.2f} left)"

        budget_list.append({
            "month": month_year,
            "limit": limit,
            "spent": spent,
            "status": status,
            "label": label
        })
    return budget_list
    

def generate_chart(labels, values, is_category_filtered, category_name=""):
    os.makedirs("static", exist_ok=True)
    chart_path = os.path.join("static", "chart.png")

    if not values:
        return False

    plt.figure(figsize=(5.5, 3.8))
    if is_category_filtered:
        plt.bar(labels, values, color="#2563eb", width=0.5)
        plt.ylabel("Amount (₹)")
        plt.title(f"{category_name} Spending by Date")
        plt.xticks(rotation=25, ha="right")
    else:
        colors = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626", "#7c3aed", "#0891b2"]
        plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=140, colors=colors)
        plt.title("Spending by Category")

    plt.tight_layout()
    plt.savefig(chart_path, dpi=100)
    plt.close()
    return True

@app.route("/")
def index():
    selected_month = request.args.get("month", "")
    selected_category = request.args.get("category", "")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 1. Build dynamic WHERE filter
    conditions = []
    params = []
    if selected_month:
        conditions.append("DATE_FORMAT(expense_date, '%Y-%m') = %s")
        params.append(selected_month)
    if selected_category:
        conditions.append("category = %s")
        params.append(selected_category)

    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

    # 2. Fetch filtered expenses
    cursor.execute(f"SELECT * FROM expenses {where_clause} ORDER BY expense_date DESC, id DESC", tuple(params))
    expenses = cursor.fetchall()

    # 3. Fetch aggregated chart data
    if selected_category:
        cursor.execute(
            f"SELECT DATE_FORMAT(expense_date, '%Y-%m-%d') AS label, SUM(amount) AS total FROM expenses {where_clause} GROUP BY expense_date ORDER BY expense_date",
            tuple(params)
        )
    else:
        cursor.execute(
            f"SELECT category AS label, SUM(amount) AS total FROM expenses {where_clause} GROUP BY category",
            tuple(params)
        )

    chart_data = cursor.fetchall()
    chart_labels = [row["label"] for row in chart_data]
    chart_values = [float(row["total"]) for row in chart_data]

    # Generate Matplotlib PNG chart
    has_chart = generate_chart(chart_labels, chart_values, bool(selected_category), selected_category)

    # 4. Fetch unique categories for filter dropdown
    cursor.execute("SELECT DISTINCT category FROM expenses ORDER BY category")
    all_categories = [row["category"] for row in cursor.fetchall()]

    # 5. Fetch budget status
    std_cursor = conn.cursor()
    budget = get_budget_status(std_cursor)
    all_budgets = get_all_budgets_status(std_cursor)

    std_cursor.close()
    cursor.close()
    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        all_categories=all_categories,
        selected_month=selected_month,
        selected_category=selected_category,
        has_chart=has_chart,
        budget=budget,
        all_budgets=all_budgets,
        current_month_num=date.today().strftime("%m"),
        current_year_num=date.today().strftime("%Y")

    )

@app.route("/add", methods=["POST"])
def add_expense():
    expense_date = request.form.get("expense_date") or date.today().strftime("%Y-%m-%d")
    amount = float(request.form["amount"])
    category = request.form["category"].capitalize()
    description = request.form["description"]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (amount, category, description, expense_date) VALUES (%s, %s, %s, %s)",
        (amount, category, description, expense_date)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("index"))


@app.route("/set_budget", methods=["POST"])
def set_budget():
    budget_month = request.form.get("budget_month")  # e.g. '11'
    budget_year = request.form.get("budget_year")    # e.g. '2026'
    month_year = f"{budget_year}-{budget_month}"     # Combines to '2026-11'
    limit = float(request.form["limit"])

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO budgets (month_year, monthly_limit) 
        VALUES (%s, %s) 
        ON DUPLICATE KEY UPDATE monthly_limit = %s
    """, (month_year, limit, limit))
    conn.commit()
    cursor.close()
    conn.close()
    # Redirect straight to that month/year so you immediately see its budget status!
    return redirect(url_for("index", year=budget_year, months=budget_month))


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_expense(id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        amount = float(request.form["amount"])
        category = request.form["category"].capitalize()
        description = request.form["description"]

        cursor.execute(
            "UPDATE expenses SET amount=%s, category=%s, description=%s WHERE id=%s",
            (amount, category, description, id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for("index"))

    cursor.execute("SELECT * FROM expenses WHERE id = %s", (id,))
    expense = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("edit.html", expense=expense)

@app.route("/delete/<int:id>")
def delete_expense(id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=False)
