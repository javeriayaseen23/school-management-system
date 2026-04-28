import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.db_manager import fetch_one

class ReportsFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Title area
        title_frame = ttk.Frame(self)
        title_frame.grid(row=0, column=0, sticky="ew", pady=20, padx=20)
        
        ttk.Label(title_frame, text="Dashboard Reports", font=("Helvetica", 18, "bold")).pack(side="left")
        ttk.Button(title_frame, text="Refresh", command=self.load_data).pack(side="right")
        
        # Content area for stats
        self.stats_frame = ttk.Frame(self)
        self.stats_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        
        # Configure columns for grid
        self.stats_frame.grid_columnconfigure(0, weight=1)
        self.stats_frame.grid_columnconfigure(1, weight=1)
        
        self.create_stat_cards()
        self.load_data()
        
    def create_stat_cards(self):
        # Card 1: Students
        self.student_card = self.create_card(self.stats_frame, "Total Students", "0", 0, 0)
        
        # Card 2: Teachers
        self.teacher_card = self.create_card(self.stats_frame, "Total Teachers", "0", 0, 1)
        
        # Card 3: Classes
        self.class_card = self.create_card(self.stats_frame, "Total Classes", "0", 1, 0)
        
        # Card 4: Fees Collected
        self.fees_collected_card = self.create_card(self.stats_frame, "Fees Collected", "$0.00", 1, 1)
        
        # Card 5: Fees Pending
        self.fees_pending_card = self.create_card(self.stats_frame, "Fees Pending", "$0.00", 2, 0)
        
    def create_card(self, parent, title, initial_value, row, col):
        card = ttk.Frame(parent, relief="ridge", borderwidth=2, padding=20)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        card.grid_rowconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)
        
        ttk.Label(card, text=title, font=("Helvetica", 14)).grid(row=0, column=0, pady=(0, 10))
        value_label = ttk.Label(card, text=initial_value, font=("Helvetica", 24, "bold"))
        value_label.grid(row=1, column=0)
        
        return value_label
        
    def load_data(self):
        # Total Students
        res = fetch_one("SELECT COUNT(*) as count FROM students")
        if res: self.student_card.config(text=str(res['count']))
        
        # Total Teachers
        res = fetch_one("SELECT COUNT(*) as count FROM teachers")
        if res: self.teacher_card.config(text=str(res['count']))
        
        # Total Classes
        res = fetch_one("SELECT COUNT(*) as count FROM classes")
        if res: self.class_card.config(text=str(res['count']))
        
        # Fees Collected
        res = fetch_one("SELECT SUM(amount) as total FROM fees WHERE status='Paid'")
        total_collected = res['total'] if res and res['total'] else 0.00
        self.fees_collected_card.config(text=f"${total_collected:.2f}")
        
        # Fees Pending
        res = fetch_one("SELECT SUM(amount) as total FROM fees WHERE status='Pending'")
        total_pending = res['total'] if res and res['total'] else 0.00
        self.fees_pending_card.config(text=f"${total_pending:.2f}")
