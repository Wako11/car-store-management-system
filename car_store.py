import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

# ---- STEP 1: DATABASE SETUP ----
def setup_database():
    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()

    # Table for Available Cars
    c.execute("""CREATE TABLE IF NOT EXISTS cars(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model TEXT,
                    year INTEGER,
                    price REAL,
                    status TEXT
                )
            """)
    # Table for Booked Cars
    c.execute("""CREATE TABLE IF NOT EXISTS bookings(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    car_id INTEGER,
                    customer_name TEXT,
                    booking_date TEXT,
                    FOREIGN KEY (car_id) REFERENCES cars (id)
                )
            """)

    # Insert sample cars only if the table is empty
    c.execute("SELECT COUNT(*) FROM cars")
    if c.fetchone()[0] == 0:
        sample_cars = [
            ("Toyota Corolla", 2022, 18500, "Available"),
            ("Honda Civic", 2023, 22000, "Available"),
            ("Ford Mustang", 2021, 31000, "Available"),
            ("Mazda CX-5", 2023, 27500, "Available"),
            ("Subaru Forester", 2022, 25000, "Available"),
        ]
        c.executemany(
            "INSERT INTO cars (model, year, price, status) VALUES (?,?,?,?)",
            sample_cars,
        )

    conn.commit()
    conn.close()

setup_database()

# ---- STEP 2: MAIN WINDOW & FRAMES ----
root = tk.Tk()
root.title("Car Store Management System")
root.geometry("800x600")
root.configure(bg="#f0f0f0")

title_label = tk.Label(root, text="Car Store Management System", font=("Helvetica", 20, "bold"), bg="#f0f0f0")
title_label.pack(pady=10)

# Frame 1: Cars Table
car_frame = tk.LabelFrame(root, text="Cars Inventory", font=("Helvetica", 14, "bold"), fg="black", padx=10, pady=10, bg="#f0f0f0")
car_frame.pack(fill='both', expand=True, padx=20, pady=5)

# Frame 2: Booking & Status Form
form_frame = tk.LabelFrame(root, text="Manage Selected Car", font=("Helvetica", 14, "bold"), fg="black", padx=10, pady=10, bg="#f0f0f0")
form_frame.pack(fill='x', padx=20, pady=5)

tk.Label(form_frame, text="Customer Name:", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=5, sticky="w")
customer_name_entry = tk.Entry(form_frame)
customer_name_entry.grid(row=0, column=1, padx=5, pady=5)

# Frame 3: Bookings Table
bookings_frame = tk.LabelFrame(root, text="Booked Cars List", font=("Helvetica", 14, "bold"), fg="black", padx=10, pady=10, bg="#f0f0f0")
bookings_frame.pack(fill='both', expand=True, padx=20, pady=5)

# ---- STEP 3: TREEVIEW TABLES ----
car_table = ttk.Treeview(car_frame, columns=("ID", "Model", "Year", "Price", "Status"), show="headings")
for col, width in [("ID", 50), ("Model", 150), ("Year", 100), ("Price", 150), ("Status", 150)]:
    car_table.heading(col, text=col)
    car_table.column(col, width=width, anchor='center')
car_table.pack(fill='both', expand=True)

booked_table = ttk.Treeview(bookings_frame, columns=("ID", "Model", "Year", "Price", "Customer Name"), show="headings")
for col, width in [("ID", 90), ("Model", 150), ("Year", 100), ("Price", 150), ("Customer Name", 200)]:
    booked_table.heading(col, text=col)
    booked_table.column(col, width=width, anchor='center')
booked_table.pack(fill='both', expand=True)

# ---- STEP 4: DATABASE & UI FUNCTIONS ----
def load_cars():
    for row in car_table.get_children():
        car_table.delete(row)

    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()
    c.execute("SELECT * FROM cars")
    rows = c.fetchall()
    conn.close()

    for row in rows:
        car_table.insert("", tk.END, values=row)

def load_bookings():
    for row in booked_table.get_children():
        booked_table.delete(row)

    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()
    c.execute("""SELECT bookings.id, cars.model, cars.year, cars.price, bookings.customer_name 
                 FROM bookings 
                 JOIN cars ON bookings.car_id = cars.id""")
    rows = c.fetchall()
    conn.close()

    for row in rows:
        booked_table.insert("", tk.END, values=row)

def book_selected_car():
    selected_item = car_table.selection()
    if not selected_item:
        messagebox.showwarning("No Selection", "Please select a car to book.")
        return

    customer_name = customer_name_entry.get().strip()
    if not customer_name:
        messagebox.showwarning("Input Error", "Please enter the customer's name.")
        return

    car_id = car_table.item(selected_item)["values"][0]

    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()

    c.execute("SELECT status FROM cars WHERE id=?", (car_id,))
    status = c.fetchone()[0]

    if status == "Booked":
        messagebox.showerror("Booking Error", "This car is already booked.")
        conn.close()
        return
    if status == "Maintenance":
        messagebox.showerror("Booking Error", "This car is under maintenance and cannot be booked.")
        conn.close()
        return

    c.execute("INSERT INTO bookings (car_id, customer_name, booking_date) VALUES (?, ?, DATE('now'))",
              (car_id, customer_name))
    c.execute("UPDATE cars SET status='Booked' WHERE id=?", (car_id,))
    
    conn.commit()
    conn.close()

    customer_name_entry.delete(0, tk.END)
    load_cars()
    load_bookings()
    messagebox.showinfo("Success", f"Car ID {car_id} has been booked for {customer_name}.")

def unbook_selected_car():
    selected_item = booked_table.selection()
    if not selected_item:
        messagebox.showwarning("No Selection", "Please select a booked car from the bottom table to unbook.")
        return

    booking_id = booked_table.item(selected_item)["values"][0]

    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()

    c.execute("SELECT car_id FROM bookings WHERE id=?", (booking_id,))
    car_id = c.fetchone()[0]

    c.execute("DELETE FROM bookings WHERE id=?", (booking_id,))
    c.execute("UPDATE cars SET status='Available' WHERE id=?", (car_id,))
    
    conn.commit()
    conn.close()

    load_cars()
    load_bookings()
    messagebox.showinfo("Success", f"Booking ID {booking_id} canceled. The car is now Available.")

def update_car_status():
    selected_item = car_table.selection()
    if not selected_item:
        messagebox.showwarning("No Selection", "Please select a car from the top table to update its status.")
        return

    car_id = car_table.item(selected_item)["values"][0]
    new_status = status_var.get()

    conn = sqlite3.connect("car_store.db")
    c = conn.cursor()

    c.execute("SELECT status FROM cars WHERE id=?", (car_id,))
    current_status = c.fetchone()[0]

    if current_status == new_status:
        messagebox.showinfo("No Change", f"Car ID {car_id} is already set to {new_status}.")
        conn.close()
        return

    # If the car was Booked and is moved to Available or Maintenance, cancel its active booking
    if current_status == "Booked" and new_status in ("Available", "Maintenance"):
        confirm = messagebox.askyesno(
            "Active Booking Found",
            f"Car ID {car_id} is currently Booked. Changing its status to {new_status} will cancel the customer's booking. Continue?"
        )
        if not confirm:
            conn.close()
            return
        c.execute("DELETE FROM bookings WHERE car_id=?", (car_id,))

    c.execute("UPDATE cars SET status=? WHERE id=?", (new_status, car_id))
    
    conn.commit()
    conn.close()

    load_cars()
    load_bookings()
    messagebox.showinfo("Success", f"Car ID {car_id} status updated to {new_status}.")

# ---- STEP 5: BUTTONS & CONTROLS ----
book_button = tk.Button(form_frame, text="Book Selected Car", command=book_selected_car, bg="#4CAF50", fg="white", font=("Helvetica", 11, "bold"))
book_button.grid(row=0, column=2, padx=10, pady=5)

unbook_button = tk.Button(form_frame, text="Unbook Selected Car", command=unbook_selected_car, bg="#f44336", fg="white", font=("Helvetica", 11, "bold"))
unbook_button.grid(row=0, column=3, padx=10, pady=5)

tk.Label(form_frame, text="Update Car Status:", bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=5, sticky="w")

status_var = tk.StringVar(value="Available")
status_dropdown = ttk.Combobox(form_frame, textvariable=status_var, values=["Available", "Maintenance"], state="readonly")
status_dropdown.grid(row=1, column=1, padx=5, pady=5)

status_button = tk.Button(form_frame, text="Update Status", command=update_car_status, bg="#2196F3", fg="white", font=("Helvetica", 11, "bold"))
status_button.grid(row=1, column=2, padx=10, pady=5)

# Load initial data
load_cars()
load_bookings()

root.mainloop()
