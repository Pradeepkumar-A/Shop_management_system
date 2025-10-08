# pip install tk pandas pillow
#pip install reportlab pillow
#pip install customtkinter reportlab pillow



import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import os

# -------------------------------
# DATABASE SETUP
# -------------------------------
conn = sqlite3.connect("shop.db")
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    quantity REAL NOT NULL
)
''')
conn.commit()

# -------------------------------
# APP WINDOW
# -------------------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("🛒 Shop Management System")
root.geometry("950x600")

# -------------------------------
# FUNCTIONS
# -------------------------------
def refresh_table():
    """Reload table data from database"""
    for item in tree.get_children():
        tree.delete(item)

    cursor.execute("SELECT * FROM products ORDER BY product_id")
    rows = cursor.fetchall()
    for i, row in enumerate(rows, start=1):
        tree.insert("", "end", iid=row[0], values=(i, row[1], row[2], row[3]))

def clear_entries():
    name_entry.delete(0, "end")
    price_entry.delete(0, "end")
    quantity_entry.delete(0, "end")

def add_product():
    """Add product to database (correct order)"""
    name = name_entry.get().strip()
    price_text = price_entry.get().strip()
    quantity_text = quantity_entry.get().strip()

    if not name:
        messagebox.showerror("Error", "Product name cannot be empty!")
        return

    try:
        price = float(price_text)
    except ValueError:
        messagebox.showerror("Error", "price must be a number!")
        return

    try:
        quantity = float(quantity_text)
    except ValueError:
        messagebox.showerror("Error", "quantity must be a number!")
        return

    # ✅ Correct order: (name, price, quantity)
    cursor.execute(
        "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
        (name, quantity, price)
    )
    conn.commit()

    messagebox.showinfo("Success", f"Product '{name}' added successfully!")
    clear_entries()
    refresh_table()

def delete_selected():
    """Delete selected rows from table and database"""
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Item", "Please select an item to delete.")
        return

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete the selected product(s)?")
    if not confirm:
        return

    for item in selected:
        product_id = item
        cursor.execute("DELETE FROM products WHERE product_id=?", (product_id,))
    conn.commit()
    refresh_table()
    messagebox.showinfo("Deleted", "Product(s) deleted successfully!")

def export_pdf():
    """Export all product data to PDF"""
    cursor.execute("SELECT name, price, quantity FROM products ORDER BY product_id")
    rows = cursor.fetchall()
    if not rows:
        messagebox.showerror("No Data", "No products to export.")
        return

    pdf_path = "Shop_Product_List.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    styles = getSampleStyleSheet()

    title = Paragraph("🛒 Shop Product List", styles["Title"])

    data = [["S.No", "Product Name", "price", "quantity (₹)"]]
    for i, row in enumerate(rows, start=1):
        data.append([i, row[0], row[1], f"{row[2]:.2f}"])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0D47A1")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 13),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey])
    ]))

    doc.build([title, table])
    messagebox.showinfo("Exported", f"PDF saved successfully at:\n{os.path.abspath(pdf_path)}")

# -------------------------------
# USER INTERFACE
# -------------------------------
header = ctk.CTkFrame(root, fg_color="#0D47A1", height=80)
header.pack(fill="x")
ctk.CTkLabel(header, text="🛒 SHOP MANAGEMENT SYSTEM",
             font=("Arial Rounded MT Bold", 28), text_color="white").pack(pady=20)

# Input Frame
input_frame = ctk.CTkFrame(root, fg_color="#f8f9fa")
input_frame.pack(pady=15)

# ✅ Correct Input Order: Product Name → price → quantity
ctk.CTkLabel(input_frame, text="Product Name:", font=("Arial", 13)).grid(row=0, column=0, padx=10, pady=10)
name_entry = ctk.CTkEntry(input_frame, width=200)
name_entry.grid(row=0, column=1, padx=10, pady=10)

ctk.CTkLabel(input_frame, text="price:", font=("Arial", 13)).grid(row=0, column=2, padx=10, pady=10)
price_entry = ctk.CTkEntry(input_frame, width=120)
price_entry.grid(row=0, column=3, padx=10, pady=10)

ctk.CTkLabel(input_frame, text="quantity (₹):", font=("Arial", 13)).grid(row=0, column=4, padx=10, pady=10)
quantity_entry = ctk.CTkEntry(input_frame, width=120)
quantity_entry.grid(row=0, column=5, padx=10, pady=10)

# Buttons
btn_frame = ctk.CTkFrame(root, fg_color="transparent")
btn_frame.pack(pady=5)

ctk.CTkButton(btn_frame, text="➕ Add Product", fg_color="#43A047", hover_color="#2E7D32",
              command=add_product, width=150).grid(row=0, column=0, padx=10)
ctk.CTkButton(btn_frame, text="🗑 Delete Selected", fg_color="#E53935", hover_color="#B71C1C",
              command=delete_selected, width=150).grid(row=0, column=1, padx=10)
ctk.CTkButton(btn_frame, text="📄 Export PDF", fg_color="#1E88E5", hover_color="#0D47A1",
              command=export_pdf, width=150).grid(row=0, column=2, padx=10)

# Product Table
table_frame = ctk.CTkFrame(root)
table_frame.pack(pady=20, fill="both", expand=True)

columns = ("S.No", "Product Name", "price", "quantity (₹)")
tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=180)

style = ttk.Style()
style.configure("Treeview.Heading", font=("Arial", 11, "bold"), foreground="#0D47A1")
style.configure("Treeview", font=("Arial", 11), rowheight=25)

tree.pack(fill="both", expand=True)
refresh_table()

root.mainloop()
conn.close()