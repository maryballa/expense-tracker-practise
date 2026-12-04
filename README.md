# Personal Expense Tracker

A desktop app for tracking your income and expenses, built with Python, Tkinter, SQLite, and Matplotlib. Add transactions, see your balance at a glance, 
and view where your money goes in a chart.

<img width="902" height="449" alt="image" src="https://github.com/user-attachments/assets/3104538c-fee4-4ff8-a595-367a8f524f34" />

## Features

- Add income and expense transactions with a category, description, and amount
- Category list changes automatically depending on whether you pick Income or Expense
- Live summary cards showing total income, total expenses, and balance (the balance turns red when negative)
- Transaction history table with color-coded rows and zebra stripes
- Delete transactions with a confirmation prompt
- Donut chart of expenses by category
- Data is saved locally in a SQLite database, so it is still there next time you open the app

## Built with

- [Python 3](https://www.python.org/)
- [Tkinter](https://docs.python.org/3/library/tkinter.html) for the interface
- [SQLite](https://www.sqlite.org/) (via Python's built-in `sqlite3`) for storage
- [Matplotlib](https://matplotlib.org/) for the chart

## Getting started

### Requirements

- Python 3.8 or newer (Tkinter and SQLite come with the standard Python installer)
- Matplotlib

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
   cd YOUR-REPO
   ```
2. Install the dependency:
   ```bash
   pip install matplotlib
   ```
3. Run the app:
   ```bash
   python main.py
   ```

The database file `expenses.db` is created automatically in the same folder the first time you run the app.

## How to use

1. Choose **Income** or **Expense** in the Type dropdown.
2. Pick a category, add an optional description, and enter an amount.
3. Click **Add** (or press Enter). The table, summary cards, and chart update right away.
4. To remove a transaction, select it in the table and click **Delete Selected**.

## Project structure

```
.
├── main.py   # the whole application
├── expenses.db  # created on first run (not tracked by git)
└── README.md
```
