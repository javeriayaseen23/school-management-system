import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import fetch_one

class LoginFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.configure(padding=20)
        
        # Center the login form
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        login_container = ttk.Frame(self, relief="groove", borderwidth=2, padding=30)
        login_container.grid(row=1, column=1, sticky="nsew")
        
        # Title
        title_label = ttk.Label(login_container, text="School Management System", font=("Helvetica", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Username
        ttk.Label(login_container, text="Username:", font=("Helvetica", 12)).grid(row=1, column=0, sticky="e", pady=10, padx=5)
        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(login_container, textvariable=self.username_var, font=("Helvetica", 12))
        self.username_entry.grid(row=1, column=1, sticky="w", pady=10, padx=5)
        
        # Password
        ttk.Label(login_container, text="Password:", font=("Helvetica", 12)).grid(row=2, column=0, sticky="e", pady=10, padx=5)
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(login_container, textvariable=self.password_var, show="*", font=("Helvetica", 12))
        self.password_entry.grid(row=2, column=1, sticky="w", pady=10, padx=5)
        
        # Login Button
        login_btn = ttk.Button(login_container, text="Login", command=self.login)
        login_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Bind enter key
        self.password_entry.bind("<Return>", lambda e: self.login())
        
    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        
        # Input Validation
        if not username or not password:
            messagebox.showerror("Validation Error", "Please enter both username and password.")
            return
            
        # Verify from database
        query = "SELECT id, username FROM sms_users WHERE username=? AND password=?"
        user = fetch_one(query, (username, password))
        
        if user:
            self.controller.show_dashboard()
        else:
            messagebox.showerror("Login Error", "Invalid Username or Password.")
