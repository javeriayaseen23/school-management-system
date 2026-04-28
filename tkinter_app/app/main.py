import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add the parent directory to sys.path so we can import from database and app
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database.db_manager import init_db
from app.login import LoginFrame
from app.dashboard import DashboardFrame

class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("School Management System")
        self.geometry("900x600")
        self.minsize(800, 500)
        
        # Initialize Database
        init_db()
        
        # Container for frames
        self.container = tk.Frame(self)
        self.container.pack(side="top", fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        self.frames = {}
        
        self.show_login()
        
    def show_login(self):
        if "LoginFrame" in self.frames:
            self.frames["LoginFrame"].destroy()
        login_frame = LoginFrame(parent=self.container, controller=self)
        self.frames["LoginFrame"] = login_frame
        login_frame.grid(row=0, column=0, sticky="nsew")
        login_frame.tkraise()
        
    def show_dashboard(self):
        if "DashboardFrame" in self.frames:
            self.frames["DashboardFrame"].destroy()
        dashboard_frame = DashboardFrame(parent=self.container, controller=self)
        self.frames["DashboardFrame"] = dashboard_frame
        dashboard_frame.grid(row=0, column=0, sticky="nsew")
        dashboard_frame.tkraise()

if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
