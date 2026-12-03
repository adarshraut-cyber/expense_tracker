# 💰 Personal Expense Tracker & Budget Alert System

A full-stack web application built with **Python, Flask, MySQL, and Matplotlib** to track daily expenses, manage monthly budgets across any year, filter historical spending, and visualize spending trends.

## ✨ Key Features
- **Full CRUD Operations:** Add expenses with custom calendar dates, view transaction history, edit records, and delete entries.
- **Multi-Month Budget Alerts:** Set budget limits for any specific month and year (`YYYY-MM`). Uses SQL `LEFT JOIN` and `COALESCE` to calculate real-time spending status (`Safe`, `>80% Warning`, or `Exceeded Alert`).
- **Dynamic Multi-Criteria Filtering:** Filter expense history by **Year**, **multiple Months**, and **multiple Categories** simultaneously using parameterized SQL `IN` clauses.
- **Automated Data Visualization:** Dynamically generates local charts via **Matplotlib**—displaying a **Category Pie Chart** for multi-category views and automatically switching to a **Daily Spending Bar Chart** when filtered to a single category.
- **SQL Injection Protection:** All database queries use parameterized `%s` placeholders, and database credentials are secured via `.env`.

## 🛠️ Tech Stack
- **Backend:** Python 3, Flask
- **Database:** MySQL (`mysql-connector-python`)
- **Visualization:** Matplotlib
- **Frontend:** HTML5, CSS3, Jinja2

## 🚀 How to Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com
cd personal-expense-tracker
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up the MySQL Database
Open MySQL Workbench or your MySQL terminal and run the `schema.sql` file to create the `expense_tracker` database and tables.

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your MySQL credentials:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=expense_tracker
```

### 5. Run the Application
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.
