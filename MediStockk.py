import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime, date

# DATABASE CONNECTION
con = sqlite3.connect("medistock_v2.db")
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    quantity INTEGER,
    price REAL,
    expiry TEXT
)
""")
con.commit()

# INSERT INITIAL MEDICINES
cur.execute("SELECT COUNT(*) FROM medicines")
count = cur.fetchone()[0]

if count == 0:
    sample_medicines = [
        ("Paracetamol", 100, 2.50, "2027-06-15"),
        ("Vitamin C", 50, 5.00, "2027-08-20"),
        ("Cetirizine", 80, 3.00, "2027-04-10"),
        ("Antacid", 40, 4.50, "2027-02-15"),
        ("ORS", 60, 15.00, "2027-01-25"),
        ("Cough Syrup", 25, 65.00, "2027-03-18"),
        ("Calcium Tablets", 8, 6.00, "2027-01-10"),
        ("Iron Tablets", 5, 4.00, "2026-12-15"),
        ("Multivitamin", 30, 8.00, "2027-09-12"),
        ("Antiseptic Cream", 15, 45.00, "2028-01-20")
    ]

    cur.executemany("""
        INSERT INTO medicines (name, quantity, price, expiry)
        VALUES (?, ?, ?, ?)
    """, sample_medicines)

    con.commit()


# MAIN WINDOW
root = tk.Tk()
root.title("MediStock - Medical Stock Management")
root.geometry("1000x700")
root.configure(bg="#EFF3F9")


# HEADING
heading = tk.Label(
    root,
    text="MEDISTOCK",
    font=("Arial", 26, "bold"),
    bg="#EFF3F9",
    fg="#244A73"
)
heading.pack(pady=10)

subtitle = tk.Label(
    root,
    text="Medical Stock Management System",
    font=("Arial", 12),
    bg="#EFF3F9"
)
subtitle.pack()


# INPUT FRAME
frame = tk.Frame(root, bg="white", padx=15, pady=15)
frame.pack(pady=15)

tk.Label(frame, text="Medicine Name", bg="white").grid(row=0, column=0, padx=8)
tk.Label(frame, text="Quantity", bg="white").grid(row=0, column=1, padx=8)
tk.Label(frame, text="Price (Rs.)", bg="white").grid(row=0, column=2, padx=8)
tk.Label(frame, text="Expiry (YYYY-MM-DD)", bg="white").grid(row=0, column=3, padx=8)

name_entry = tk.Entry(frame, width=18)
name_entry.grid(row=1, column=0, padx=8, pady=10)

qty_entry = tk.Entry(frame, width=10)
qty_entry.grid(row=1, column=1, padx=8)

price_entry = tk.Entry(frame, width=10)
price_entry.grid(row=1, column=2, padx=8)

expiry_entry = tk.Entry(frame, width=16)
expiry_entry.grid(row=1, column=3, padx=8)


# MEDICINE TABLE
columns = ("ID", "Medicine", "Quantity", "Price", "Expiry")

table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:
    table.heading(col, text=col)
    table.column(col, anchor="center", width=170)

table.pack(pady=10, padx=20, fill="x")


# DASHBOARD
dashboard = tk.Label(
    root,
    text="",
    font=("Arial", 12, "bold"),
    bg="#EFF3F9",
    fg="#244A73"
)
dashboard.pack(pady=5)


def update_dashboard():
    cur.execute("SELECT COUNT(*), SUM(quantity) FROM medicines")
    result = cur.fetchone()

    count = result[0]
    quantity = result[1] if result[1] else 0

    dashboard.config(
        text=f"Total Medicines: {count}    |    Total Stock: {quantity}"
    )


# VIEW MEDICINES
def view_medicines():
    for row in table.get_children():
        table.delete(row)

    cur.execute("SELECT * FROM medicines")

    for medicine in cur.fetchall():
        table.insert("", tk.END, values=medicine)

    update_dashboard()


# ADD MEDICINE
def add_medicine():
    name = name_entry.get().strip()
    qty = qty_entry.get().strip()
    price = price_entry.get().strip()
    expiry = expiry_entry.get().strip()

    if not name or not qty or not price or not expiry:
        messagebox.showwarning("Warning", "Fill all fields!")
        return

    try:
        qty = int(qty)
        price = float(price)
        datetime.strptime(expiry, "%Y-%m-%d")

        if qty < 0 or price < 0:
            raise ValueError

        cur.execute("""
            INSERT INTO medicines (name, quantity, price, expiry)
            VALUES (?, ?, ?, ?)
        """, (name, qty, price, expiry))

        con.commit()

        messagebox.showinfo("Success", "Medicine added successfully!")

        name_entry.delete(0, tk.END)
        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        expiry_entry.delete(0, tk.END)

        view_medicines()

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter valid quantity, price and expiry date!"
        )


# SEARCH MEDICINE
def search_medicine():
    keyword = search_entry.get().strip()

    for row in table.get_children():
        table.delete(row)

    cur.execute(
        "SELECT * FROM medicines WHERE name LIKE ?",
        ('%' + keyword + '%',)
    )

    for medicine in cur.fetchall():
        table.insert("", tk.END, values=medicine)


# DELETE MEDICINE
def delete_medicine():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a medicine!")
        return

    medicine_id = table.item(selected[0])["values"][0]

    cur.execute(
        "DELETE FROM medicines WHERE id=?",
        (medicine_id,)
    )

    con.commit()

    messagebox.showinfo("Success", "Medicine deleted!")
    view_medicines()


# UPDATE MEDICINE
def update_medicine():
    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a medicine!")
        return

    medicine_id = table.item(selected[0])["values"][0]

    try:
        qty = int(qty_entry.get())
        price = float(price_entry.get())
        expiry = expiry_entry.get().strip()

        datetime.strptime(expiry, "%Y-%m-%d")

        if qty < 0 or price < 0:
            raise ValueError

        cur.execute("""
            UPDATE medicines
            SET quantity=?, price=?, expiry=?
            WHERE id=?
        """, (qty, price, expiry, medicine_id))

        con.commit()

        view_medicines()

        messagebox.showinfo("Success", "Medicine updated!")

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter valid quantity, price and expiry!"
        )


# STOCK AND EXPIRY ALERTS
def show_alerts():
    cur.execute("SELECT name, quantity, expiry FROM medicines")
    medicines = cur.fetchall()

    alerts = []

    for name, qty, expiry in medicines:

        if qty <= 10:
            alerts.append(name + " - Low Stock!")

        try:
            expiry_date = datetime.strptime(
                expiry, "%Y-%m-%d"
            ).date()

            if expiry_date < date.today():
                alerts.append(name + " - Expired!")

            elif (expiry_date - date.today()).days <= 30:
                alerts.append(name + " - Expiring Soon!")

        except ValueError:
            pass

    if alerts:
        messagebox.showwarning(
            "Medicine Alerts",
            "\n".join(alerts)
        )
    else:
        messagebox.showinfo(
            "Alerts",
            "No stock or expiry alerts!"
        )


# BUTTON FRAME
button_frame = tk.Frame(root, bg="#EFF3F9")
button_frame.pack(pady=12)

tk.Button(
    button_frame,
    text="Add Medicine",
    command=add_medicine,
    bg="#2878C8",
    fg="white",
    width=14
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame,
    text="Update",
    command=update_medicine,
    bg="#299B75",
    fg="white",
    width=12
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame,
    text="Delete",
    command=delete_medicine,
    bg="#D9534F",
    fg="white",
    width=12
).grid(row=0, column=2, padx=5)

tk.Button(
    button_frame,
    text="View All",
    command=view_medicines,
    bg="#5555A5",
    fg="white",
    width=12
).grid(row=0, column=3, padx=5)

tk.Button(
    button_frame,
    text="Stock Alerts",
    command=show_alerts,
    bg="#E39B28",
    fg="white",
    width=12
).grid(row=0, column=4, padx=5)


# SEARCH FRAME
search_frame = tk.Frame(root, bg="#EFF3F9")
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, width=30)
search_entry.grid(row=0, column=0, padx=5)

tk.Button(
    search_frame,
    text="Search Medicine",
    command=search_medicine,
    bg="#244A73",
    fg="white",
    width=18
).grid(row=0, column=1, padx=5)


# RUN APPLICATION
view_medicines()

root.mainloop()

con.close()
