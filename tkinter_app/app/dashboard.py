import tkinter as tk
from tkinter import ttk

class DashboardFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Sidebar
        self.sidebar = ttk.Frame(self, relief="raised", width=200)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False) # Keep width fixed
        
        # Main Content Area
        self.main_area = ttk.Frame(self, relief="sunken", borderwidth=1)
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_rowconfigure(0, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)
        
        # Title in Sidebar
        title = ttk.Label(self.sidebar, text="SMS", font=("Helvetica", 18, "bold"))
        title.grid(row=0, column=0, pady=20)
        
        # Add sidebar buttons
        self._add_sidebar_button("Students", self.show_students, 1)
        self._add_sidebar_button("Teachers", self.show_teachers, 2)
        self._add_sidebar_button("Classes", self.show_classes, 3)
        self._add_sidebar_button("Attendance", self.show_attendance, 4)
        self._add_sidebar_button("Fees", self.show_fees, 5)
        self._add_sidebar_button("Reports", self.show_reports, 6)
        self._add_sidebar_button("Logout", self.logout, 8)
        
        # Push logout to bottom
        self.sidebar.grid_rowconfigure(7, weight=1)
        
        # Default view
        self.show_placeholder("Welcome to School Management System\n\nSelect a module from the sidebar.")
        
    def _add_sidebar_button(self, text, command, row):
        btn = ttk.Button(self.sidebar, text=text, command=command)
        btn.grid(row=row, column=0, sticky="ew", padx=10, pady=10)
        
    def show_placeholder(self, text):
        for widget in self.main_area.winfo_children():
            widget.destroy()
        lbl = ttk.Label(self.main_area, text=text, font=("Helvetica", 16), justify="center")
        lbl.place(relx=0.5, rely=0.5, anchor="center")

    def show_students(self):
        try:
            from app.student import StudentFrame
            self._show_frame(StudentFrame)
        except ImportError:
            self.show_placeholder("Students Module\n(Under Development)")
        
    def show_teachers(self):
        try:
            from app.teacher import TeacherFrame
            self._show_frame(TeacherFrame)
        except ImportError:
            self.show_placeholder("Teachers Module\n(Under Development)")

    def show_classes(self):
        try:
            from app.class_schedule import ClassScheduleFrame
            self._show_frame(ClassScheduleFrame)
        except ImportError:
            self.show_placeholder("Classes Module\n(Under Development)")

    def show_attendance(self):
        try:
            from app.attendance import AttendanceFrame
            self._show_frame(AttendanceFrame)
        except ImportError:
            self.show_placeholder("Attendance Module\n(Under Development)")

    def show_fees(self):
        try:
            from app.fees import FeesFrame
            self._show_frame(FeesFrame)
        except ImportError:
            self.show_placeholder("Fees Module\n(Under Development)")

    def show_reports(self):
        try:
            from app.reports import ReportsFrame
            self._show_frame(ReportsFrame)
        except ImportError:
            self.show_placeholder("Reports Module\n(Under Development)")
        
    def _show_frame(self, frame_class):
        for widget in self.main_area.winfo_children():
            widget.destroy()
        frame = frame_class(parent=self.main_area, controller=self.controller)
        frame.grid(row=0, column=0, sticky="nsew")
        
    def logout(self):
        self.controller.show_login()
