import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import execute_query, fetch_all

class ClassScheduleFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.teachers = []
        self.teacher_dict = {} # Mapping name -> id
        
        self.create_form()
        self.create_table()
        self.load_data()
        
    def fetch_teachers(self):
        query = "SELECT id, name FROM teachers"
        rows = fetch_all(query)
        self.teacher_dict = {row['name']: row['id'] for row in rows}
        self.teachers = list(self.teacher_dict.keys())
        if hasattr(self, 'teacher_combo'):
            self.teacher_combo['values'] = self.teachers
            
    def create_form(self):
        form_frame = ttk.LabelFrame(self, text="Class & Schedule Management", padding=10)
        form_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Fields
        ttk.Label(form_frame, text="Class Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.class_name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.class_name_var).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Subject:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.subject_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.subject_var).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Assign Teacher:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.teacher_var = tk.StringVar()
        self.teacher_combo = ttk.Combobox(form_frame, textvariable=self.teacher_var, state="readonly")
        self.teacher_combo.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Assign", command=self.add_class).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_class).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Remove", command=self.delete_class).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)
        
    def create_table(self):
        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("ID", "Class Name", "Subject", "Teacher")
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
        self.fetch_teachers()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        query = """
        SELECT c.id, c.class_name, c.subject, t.name as teacher_name 
        FROM classes c
        LEFT JOIN teachers t ON c.teacher_id = t.id
        """
        rows = fetch_all(query)
        for row in rows:
            t_name = row['teacher_name'] if row['teacher_name'] else "Unassigned"
            self.tree.insert("", "end", values=(row['id'], row['class_name'], row['subject'], t_name))
            
    def clear_form(self):
        self.class_name_var.set("")
        self.subject_var.set("")
        self.teacher_var.set("")
        self.selected_id = None
        
    def on_select(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item[0], 'values')
            self.selected_id = values[0]
            self.class_name_var.set(values[1])
            self.subject_var.set(values[2])
            # Set combo box value if teacher exists
            t_name = values[3]
            if t_name in self.teachers:
                self.teacher_combo.set(t_name)
            else:
                self.teacher_combo.set("")
                
    def validate_input(self):
        if not self.class_name_var.get().strip():
            messagebox.showerror("Validation Error", "Class Name is required.")
            return False
        return True
        
    def get_teacher_id(self):
        t_name = self.teacher_var.get()
        return self.teacher_dict.get(t_name, None)
        
    def add_class(self):
        if not self.validate_input(): return
        
        teacher_id = self.get_teacher_id()
        
        query = "INSERT INTO classes (class_name, teacher_id, subject) VALUES (?, ?, ?)"
        params = (self.class_name_var.get().strip(), teacher_id, self.subject_var.get().strip())
        if execute_query(query, params):
            messagebox.showinfo("Success", "Class assignment created successfully.")
            self.clear_form()
            self.load_data()
        else:
            messagebox.showerror("Database Error", "Could not assign class.")
            
    def update_class(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select an assignment to update.")
            return
        if not self.validate_input(): return
            
        teacher_id = self.get_teacher_id()
            
        query = "UPDATE classes SET class_name=?, teacher_id=?, subject=? WHERE id=?"
        params = (self.class_name_var.get().strip(), teacher_id, self.subject_var.get().strip(), self.selected_id)
        if execute_query(query, params):
            messagebox.showinfo("Success", "Class assignment updated successfully.")
            self.clear_form()
            self.load_data()
            
    def delete_class(self):
        if not hasattr(self, 'selected_id') or not self.selected_id:
            messagebox.showerror("Selection Error", "Please select an assignment to remove.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to remove this assignment?"):
            query = "DELETE FROM classes WHERE id=?"
            if execute_query(query, (self.selected_id,)):
                messagebox.showinfo("Success", "Assignment removed successfully.")
                self.clear_form()
                self.load_data()
