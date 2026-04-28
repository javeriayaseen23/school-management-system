import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from datetime import date

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import execute_query, fetch_all

class AttendanceFrame(ttk.Frame):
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
        form_frame = ttk.LabelFrame(self, text="Attendance Tracking", padding=10)
        form_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Fields
        ttk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.date_var = tk.StringVar(value=date.today().strftime('%Y-%m-%d'))
        ttk.Entry(form_frame, textvariable=self.date_var).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Student:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(form_frame, textvariable=self.student_var, state="readonly", width=30)
        self.student_combo.grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Status:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.status_var = tk.StringVar(value="Present")
        status_frame = ttk.Frame(form_frame)
        status_frame.grid(row=1, column=1, columnspan=3, sticky="w", padx=5)
        ttk.Radiobutton(status_frame, text="Present", variable=self.status_var, value="Present").pack(side="left", padx=5)
        ttk.Radiobutton(status_frame, text="Absent", variable=self.status_var, value="Absent").pack(side="left", padx=5)
        ttk.Radiobutton(status_frame, text="Late", variable=self.status_var, value="Late").pack(side="left", padx=5)
        
        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Mark", command=self.add_attendance).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_attendance).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_attendance).pack(side="left", padx=5)
        
    def create_table(self):
        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("ID", "Date", "Student", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
            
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
        SELECT a.id, a.date, s.name, s.roll_no, a.status 
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        ORDER BY a.date DESC
        """
        rows = fetch_all(query)
        for row in rows:
            student_display = f"{row['name']} ({row['roll_no']})"
            self.tree.insert("", "end", values=(row['id'], row['date'], student_display, row['status']))
            
    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item[0], 'values')
            self.selected_id = values[0]
            self.date_var.set(values[1])
            if values[2] in self.students:
                self.student_combo.set(values[2])
            self.status_var.set(values[3])
                
    def validate_input(self):
        if not self.date_var.get().strip() or not self.student_var.get().strip():
            messagebox.showerror("Validation Error", "Date and Student are required.")
            return False
        return True
        
    def get_student_id(self):
        return self.student_dict.get(self.student_var.get(), None)
        
    def add_attendance(self):
        if not self.validate_input(): return
        
        student_id = self.get_student_id()
        if not student_id:
            messagebox.showerror("Error", "Invalid student selection.")
            return
            
        query = "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)"
        params = (student_id, self.date_var.get().strip(), self.status_var.get())
        if execute_query(query, params):
            messagebox.showinfo("Success", "Attendance marked successfully.")
            self.load_data()
        else:
            messagebox.showerror("Database Error", "Could not mark attendance.")
            
    def update_attendance(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a record to update.")
            return
        if not self.validate_input(): return
            
        student_id = self.get_student_id()
            
        query = "UPDATE attendance SET student_id=?, date=?, status=? WHERE id=?"
        params = (student_id, self.date_var.get().strip(), self.status_var.get(), self.selected_id)
        if execute_query(query, params):
            messagebox.showinfo("Success", "Attendance updated successfully.")
            self.load_data()
            
    def delete_attendance(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select a record to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this attendance record?"):
            query = "DELETE FROM attendance WHERE id=?"
            if execute_query(query, (self.selected_id,)):
                messagebox.showinfo("Success", "Record deleted successfully.")
                self.load_data()
