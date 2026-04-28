import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import execute_query, fetch_all

class StudentFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.create_form()
        self.create_table()
        self.load_data()
        
    def create_form(self):
        form_frame = ttk.LabelFrame(self, text="Student Registration", padding=10)
        form_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Fields
        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Roll No:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.roll_no_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.roll_no_var).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Class:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.class_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.class_var).grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Contact:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.contact_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.contact_var).grid(row=1, column=3, padx=5, pady=5, sticky="w")
        
        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add", command=self.add_student).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_student).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_student).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)
        
    def create_table(self):
        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("ID", "Name", "Roll No", "Class", "Contact")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
            
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky='ns')
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        query = "SELECT id, name, roll_no, class_name, contact FROM students"
        rows = fetch_all(query)
        for row in rows:
            self.tree.insert("", "end", values=(row['id'], row['name'], row['roll_no'], row['class_name'], row['contact']))
            
    def clear_form(self):
        self.name_var.set("")
        self.roll_no_var.set("")
        self.class_var.set("")
        self.contact_var.set("")
        self.selected_id = None
        
    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item[0], 'values')
            self.selected_id = values[0]
            self.name_var.set(values[1])
            self.roll_no_var.set(values[2])
            self.class_var.set(values[3])
            self.contact_var.set(values[4])
            
    def validate_input(self):
        if not self.name_var.get().strip() or not self.roll_no_var.get().strip():
            messagebox.showerror("Validation Error", "Name and Roll No are required fields.")
            return False
        return True
        
    def add_student(self):
        if not self.validate_input(): return
        
        query = "INSERT INTO students (name, roll_no, class_name, contact) VALUES (?, ?, ?, ?)"
        params = (self.name_var.get().strip(), self.roll_no_var.get().strip(), self.class_var.get().strip(), self.contact_var.get().strip())
        if execute_query(query, params):
            messagebox.showinfo("Success", "Student added successfully.")
            self.clear_form()
            self.load_data()
        else:
            messagebox.showerror("Database Error", "Could not add student. Make sure Roll No is unique.")
            
    def update_student(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a student to update.")
            return
        if not self.validate_input(): return
            
        query = "UPDATE students SET name=?, roll_no=?, class_name=?, contact=? WHERE id=?"
        params = (self.name_var.get().strip(), self.roll_no_var.get().strip(), self.class_var.get().strip(), self.contact_var.get().strip(), self.selected_id)
        if execute_query(query, params):
            messagebox.showinfo("Success", "Student updated successfully.")
            self.clear_form()
            self.load_data()
            
    def delete_student(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a student to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this student?"):
            query = "DELETE FROM students WHERE id=?"
            if execute_query(query, (self.selected_id,)):
                messagebox.showinfo("Success", "Student deleted successfully.")
                self.clear_form()
                self.load_data()
