import tkinter as tk
from tkinter import ttk, messagebox

import sqlite3
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# Sharper rendering on high-DPI Windows screens
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

EXPENSE_CATEGORIES = ["Supermarket", "Bills", "Shopping", "Entertainment", "Other"]
INCOME_CATEGORIES = ["Salary", "Other"]

#------------   COLOR THEME   ------------
BG = "#EEF2FF"            #soft indigo-tinted window background
CARD = "#FFFFFF"          #white panels
BORDER = "#C7D2FE"        #light indigo border
TEXT = "#1E1B4B"          #dark indigo text
MUTED = "#6B7280"         #gray for small labels
PRIMARY = "#6366F1"       #indigo (main buttons, balance)
PRIMARY_DARK = "#4F46E5"  #hover color for the main button
GREEN = "#10B981"
RED = "#EF4444"
RED_DARK = "#DC2626"
HEADER = "#1E1B4B"
INPUT_BG = "#F8FAFC"
ZEBRA = "#F5F7FF"         #alternate row color in the table
SELECT = "#E0E7FF"        #selected row color

#colors for the pie slices
CHART_COLORS = ["#6366F1", "#10B981", "#F59E0B", "#EF4444", "#06B6D4",
                "#8B5CF6", "#EC4899", "#84CC16"]

window = tk.Tk()
window.title("Personal Expense Tracker")
window.geometry("1800x850")
window.configure(bg=BG)

#------------ DATABASE SETUP -------------
connection = sqlite3.connect("expenses.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id  INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    date TEXT NOT NULL,
    amount REAL NOT NULL
)
""")

connection.commit()

#------------   FUNCTIONS   ------------

def update_categories(event=None):
    if type_box.get() == "Expense":
        category_entry["values"] = EXPENSE_CATEGORIES
    else:
        category_entry["values"] = INCOME_CATEGORIES
    category_entry.set("")


def update_summary():
    cursor.execute('''
        SELECT
            SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END),
            SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END)
        FROM transactions
    ''')

    income, expense = cursor.fetchone()
    income = income or 0
    expense = expense or 0
    balance = income - expense

    summary_labels["Income"].config(text=f"{income:,.2f} €")
    summary_labels["Expenses"].config(text=f"{expense:,.2f} €")
    #balance turns red when it is negative
    summary_labels["Balance"].config(text=f"{balance:,.2f} €",
                                     fg=PRIMARY if balance >= 0 else RED)


def update_pie():
    ax.clear()

    cursor.execute('''
        SELECT category, SUM(amount)
        FROM transactions
        WHERE type = 'Expense'
        GROUP BY category
        ORDER BY SUM(amount) DESC
    ''')
    data = cursor.fetchall()

    if data:
        labels = [row[0] for row in data]
        values = [row[1] for row in data]
        total = sum(values)
        colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(values))]

        #width=0.3 turns the pie into a donut
        wedges, texts = ax.pie(values, colors=colors, startangle=90,
                               wedgeprops=dict(width=0.3, edgecolor=CARD, linewidth=2))

        #total in the middle of the donut
        ax.text(0, 0, f"{total:,.0f}€", ha="center", va="center",
                fontsize=12, fontweight="bold", color=TEXT)

        #legend on the right: "Category  25%"
        legend_labels = [f"{name}  {value / total * 100:.0f}%"
                         for name, value in zip(labels, values)]
        ax.legend(wedges, legend_labels, loc="center left",
                  bbox_to_anchor=(1, 0.5), frameon=False, labelcolor=TEXT)
    else:
        ax.text(0.5, 0.5, "No expense data yet", ha="center", va="center",
                color=MUTED, transform=ax.transAxes)
        ax.axis("off")

    ax.set_title("Expense Distribution", fontname="Arial", color=TEXT, fontweight="bold", loc="left")
    canvas.draw()


def load_transactions():
    for row in table.get_children():
        table.delete(row)

    cursor.execute("""
        SELECT id, date, type, category, description, amount
        FROM transactions
        ORDER BY date DESC
    """)
    for index, (tid, tdate, ttype, category, description, amount) in enumerate(cursor.fetchall()):
        sign = "+" if ttype == "Income" else "-"
        #each row gets two tags: its type (text color) and odd/even (background)
        table.insert("", "end",
                     values=(tid, tdate, ttype, category, description,
                             f"{sign} {amount:,.2f}"),
                     tags=(ttype, "odd" if index % 2 else "even"))

    update_summary()
    update_pie()


def add_transaction(event=None):
    ttype = type_box.get()
    category = category_entry.get().strip()
    description = description_entry.get().strip()
    amount_str = amount_entry.get().strip().replace(",", ".")

    if not ttype or not category or not amount_str:
        messagebox.showerror("Input Error", "Fields are required.")
        return

    try:
        amount = float(amount_str)
        if amount <= 0:
            messagebox.showerror("Input Error", "Amount must be positive.")
            return
    except ValueError:
        messagebox.showerror("Input Error", "Invalid amount format.")
        return

    cursor.execute('''
        INSERT INTO transactions (type, category, description, date, amount)
        VALUES (?, ?, ?, ?, ?)
    ''', (ttype, category, description, datetime.now().strftime("%Y-%m-%d"), amount))
    connection.commit()

    category_entry.set("")
    description_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)

    load_transactions()


def delete_transaction():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Please select a transaction first.")
        return

    if not messagebox.askyesno("Confirm Delete", "Delete this transaction?"):
        return

    transaction_id = table.item(selected[0], "values")[0]

    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    connection.commit()
    load_transactions()


def close_app():
    connection.close()
    window.destroy()

#------------   STYLE HELPERS   ------------
#a white panel with a thin colored border
def make_card(parent):
    return tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)


#a flat colored button that changes color when the mouse hovers over it
def make_button(parent, text, command, bg, hover):
    button = tk.Button(parent, text=text, command=command,
                       bg=bg, fg="white",
                       activebackground=hover, activeforeground="white",
                       relief="flat", bd=0, cursor="hand2",
                       font=("Arial", 10, "bold"), padx=16, pady=6)
    button.bind("<Enter>", lambda e: button.config(bg=hover))
    button.bind("<Leave>", lambda e: button.config(bg=bg))
    return button


#a flat text box with a border that turns indigo when you click into it
def make_entry(parent, width):
    return tk.Entry(parent, width=width, font=("Arial", 11),
                    relief="flat", bd=0, bg=INPUT_BG, fg=TEXT,
                    insertbackground=TEXT, highlightthickness=1,
                    highlightbackground=BORDER, highlightcolor=PRIMARY)


#------------   ttk STYLES (table, scrollbar, combobox)   ------------
style = ttk.Style()
style.theme_use("clam")  #the default theme ignores most color settings

style.configure("Treeview", background=CARD, fieldbackground=CARD,
                foreground=TEXT, rowheight=28, borderwidth=0,
                font=("Arial", 10))
style.configure("Treeview.Heading", background=HEADER, foreground="white",
                font=("Arial", 10, "bold"), relief="flat", padding=(6, 6))
style.map("Treeview.Heading", background=[("active", PRIMARY_DARK)])
style.map("Treeview", background=[("selected", SELECT)],
          foreground=[("selected", TEXT)])
style.configure("Vertical.TScrollbar", background=BORDER, troughcolor=CARD,
                bordercolor=CARD, arrowcolor=MUTED)
style.configure("TCombobox", fieldbackground=INPUT_BG, background=INPUT_BG,
                foreground=TEXT, bordercolor=BORDER, arrowcolor=MUTED)

#------------   GUI LAYOUT   ------------
# ---------- HEADER ----------
header = tk.Frame(window, bg=HEADER)
header.pack(fill="x")
tk.Label(header, text="💰  Personal Expense Tracker", font=("Arial", 18, "bold"),
         bg=HEADER, fg="white").pack(side="left", padx=25, pady=15)
tk.Label(header, text=datetime.now().strftime("%A, %d %B %Y"), font=("Arial", 11),
         bg=HEADER, fg="#A5B4FC").pack(side="right", padx=25)

# ---------- SUMMARY (3 boxes side by side) ----------
summary = tk.Frame(window, bg=BG)
summary.pack(fill="x", padx=10, pady=(15, 5))

summary_labels = {}

for col, (name, color) in enumerate((("Balance", PRIMARY),
                                     ("Income", GREEN),
                                     ("Expenses", RED))):
    summary.columnconfigure(col, weight=1)
    box = make_card(summary)
    box.grid(row=0, column=col, sticky="ew", padx=8)

    tk.Frame(box, bg=color, height=4).pack(fill="x")   #colored stripe on top of the card

    tk.Label(box, text=name.upper(), font=("Arial", 9, "bold"),
             bg=CARD, fg=MUTED).pack(anchor="w", padx=15, pady=(10, 0))

    value_label = tk.Label(box, text="0.00€", font=("Arial", 20, "bold"),
                           bg=CARD, fg=color)
    value_label.pack(anchor="w", padx=15, pady=(0, 12))
    summary_labels[name] = value_label

# ---------- BODY (left and right areas) ----------
body = tk.Frame(window, bg=BG)
body.pack(fill="both", expand=True, padx=10, pady=(5, 15))
body.columnconfigure(0, weight=3)
body.columnconfigure(1, weight=2)
body.rowconfigure(0, weight=1)

left = tk.Frame(body, bg=BG)
left.grid(row=0, column=0, sticky="nsew")

right = make_card(body)
right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

# ---------- LEFT TOP: FORM ----------
form = make_card(left)
form.pack(fill="x", pady=(0, 10), padx=(8, 0))

form_inner = tk.Frame(form, bg=CARD)
form_inner.pack(fill="x", padx=12, pady=12)


def field_label(text, column):
    tk.Label(form_inner, text=text, bg=CARD, fg=MUTED,
             font=("Arial", 9, "bold")).grid(row=0, column=column, sticky="w", padx=5)


field_label("TYPE", 0)
type_box = ttk.Combobox(form_inner, values=["Income", "Expense"], state="readonly", width=10)
type_box.set("Expense")
type_box.grid(row=1, column=0, padx=5, pady=(4, 0), ipady=3)

field_label("CATEGORY", 1)
category_entry = ttk.Combobox(form_inner, width=15)
category_entry.grid(row=1, column=1, padx=5, pady=(4, 0), ipady=3)

field_label("DESCRIPTION", 2)
description_entry = make_entry(form_inner, 25)
description_entry.grid(row=1, column=2, padx=5, pady=(4, 0), ipady=5)

field_label("AMOUNT (€)", 3)
amount_entry = make_entry(form_inner, 10)
amount_entry.grid(row=1, column=3, padx=5, pady=(4, 0), ipady=5)

make_button(form_inner, "＋ Add", add_transaction, PRIMARY, PRIMARY_DARK).grid(
    row=1, column=4, padx=(12, 5), pady=(4, 0))

type_box.bind("<<ComboboxSelected>>", update_categories)
for widget in (category_entry, description_entry, amount_entry):
    widget.bind("<Return>", add_transaction)
update_categories()

# ---------- LEFT BOTTOM: TABLE ----------
table_frame = make_card(left)
table_frame.pack(fill="both", expand=True, padx=(8, 0))

table_top = tk.Frame(table_frame, bg=CARD)
table_top.pack(fill="x", padx=12, pady=(10, 6))

tk.Label(table_top, text="Transaction History", font=("Arial", 12, "bold"),
         bg=CARD, fg=TEXT).pack(side="left")

make_button(table_top, "🗑 Delete Selected", delete_transaction, RED, RED_DARK).pack(side="right")

table_body = tk.Frame(table_frame, bg=CARD)
table_body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

columns = ("ID", "Date", "Type", "Category", "Description", "Amount")
table = ttk.Treeview(table_body, columns=columns, show="headings")
widths = {"ID": 60, "Date": 110, "Type": 100,
          "Category": 150, "Description": 280, "Amount": 130}

for column in columns:
    #Amount is right-aligned, text columns left-aligned, the rest centered
    align = "e" if column == "Amount" else "w"

    table.heading(column, text=column, anchor=align)
    table.column(column, width=widths[column], anchor=align)

table.tag_configure("even", background=CARD)
table.tag_configure("odd", background=ZEBRA)
table.tag_configure("Income", foreground="#047857")
table.tag_configure("Expense", foreground=RED_DARK)

scrollbar = ttk.Scrollbar(table_body, orient="vertical", command=table.yview)
table.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
table.pack(fill="both", expand=True)

# ---------- RIGHT: GRAPH AREA ----------
tk.Label(right, text="Financial Analytics", font=("Arial", 12, "bold"),
         bg=CARD, fg=TEXT).pack(anchor="center", padx=12, pady=(10, 0)) 

figure = Figure(figsize=(4, 4), dpi=90, constrained_layout=True)
figure.patch.set_facecolor(CARD)    #chart background matches the white card
ax = figure.add_subplot(111)
ax.set_facecolor(CARD)

canvas = FigureCanvasTkAgg(figure, master=right)
canvas.get_tk_widget().configure(bg=CARD, highlightthickness=0)
canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)


load_transactions()
window.protocol("WM_DELETE_WINDOW", close_app)
window.mainloop()