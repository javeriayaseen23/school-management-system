import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from datetime import date

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import execute_query, fetch_all

class FeesFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.students = []
        self.student_dict = {}
        
        self.create_form()
        self.create_table()
        self.load_data()
        
    def fetch_students(self):
        query = "SELECT id, name, roll_no FROM students"
        rows = fetch_all(query)
        self.student_dict = {f"{row['name']} ({row['roll_no']})": row['id'] for row in rows}
        self.students = list(self.student_dict.keys())
        if hasattr(self, 'student_combo'):
            self.student_combo['values'] = self.students
            
    def create_form(self):
        form_frame = ttk.LabelFrame(self, text="Fee Management", padding=10)
        form_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Fields
        ttk.Label(form_frame, text="Student:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(form_frame, textvariable=self.student_var, state="readonly", width=30)
        self.student_combo.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Amount:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.amount_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.amount_var).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Status:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.status_var = tk.StringVar(value="Pending")
        self.status_combo = ttk.Combobox(form_frame, textvariable=self.status_var, values=["Paid", "Pending"], state="readonly")
        self.status_combo.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Date Paid:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.date_var = tk.StringVar(value=date.today().strftime('%Y-%m-%d'))
        ttk.Entry(form_frame, textvariable=self.date_var).grid(row=1, column=3, padx=5, pady=5, sticky="w")
        
        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Record", command=self.add_fee).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_fee).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_fee).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)
        
    def create_table(self):
        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("ID", "Student", "Amount", "Status", "Date Paid")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
            
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky='ns')
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
    def load_data(self):
        self.fetch_students()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        query = """
        SELECT f.id, s.name, s.roll_no, f.amount, f.status, f.date_paid 
        FROM fees f
        JOIN students s ON f.student_id = s.id
        ORDER BY f.id DESC
        """
        rows = fetch_all(query)
        for row in rows:
            student_display = f"{row['name']} ({row['roll_no']})"
            self.tree.insert("", "end", values=(row['id'], student_display, row['amount'], row['status'], row['date_paid']))
            
    def clear_form(self):
        self.student_var.set("")
        self.amount_var.set("")
        self.status_var.set("Pending")
        self.date_var.set(date.today().strftime('%Y-%m-%d'))
        self.selected_id = None
        
    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item[0], 'values')
            self.selected_id = values[0]
            if values[1] in self.students:
                self.student_combo.set(values[1])
            self.amount_var.set(values[2])
            self.status_combo.set(values[3])
            self.date_var.set(values[4] if values[4] != 'None' else "")
            
    def validate_input(self):
        if not self.student_var.get().strip():
            messagebox.showerror("Validation Error", "Student selection is required.")
            return False
            
        amount_str = self.amount_var.get().strip()
        if not amount_str:
            messagebox.showerror("Validation Error", "Amount is required.")
            return False
            
        try:
            float(amount_str)
        except ValueError:
            messagebox.showerror("Validation Error", "Amount must be a valid number.")
            return False
            
        return True
        
    def get_student_id(self):
        return self.student_dict.get(self.student_var.get(), None)
        
    def add_fee(self):
        if not self.validate_input(): return
        
        student_id = self.get_student_id()
        if not student_id:
            messagebox.showerror("Error", "Invalid student selection.")
            return
            
        query = "INSERT INTO fees (student_id, amount, status, date_paid) VALUES (?, ?, ?, ?)"
        date_val = self.date_var.get().strip()
        if not date_val: date_val = None
        
        params = (student_id, float(self.amount_var.get().strip()), self.status_var.get(), date_val)
        if execute_query(query, params):
            messagebox.showinfo("Success", "Fee record added successfully.")
            self.clear_form()
            self.load_data()
        else:
            messagebox.showerror("Database Error", "Could not add fee record.")
            
    def update_fee(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a record to update.")
            return
        if not self.validate_input(): return
            
        student_id = self.get_student_id()
            
        query = "UPDATE fees SET student_id=?, amount=?, status=?, date_paid=? WHERE id=?"
        date_val = self.date_var.get().strip()
        if not date_val: date_val = None
        
        params = (student_id, float(self.amount_var.get().strip()), self.status_var.get(), date_val, self.selected_id)
        if execute_query(query, params):
            messagebox.showinfo("Success", "Fee record updated successfully.")
            self.clear_form()
            self.load_data()
            
    def delete_fee(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a record to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this fee record?"):
            query = "DELETE FROM fees WHERE id=?"
            if execute_query(query, (self.selected_id,)):
                messagebox.showinfo("Success", "Record deleted successfully.")
                self.clear_form()
                self.load_data()
