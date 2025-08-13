import customtkinter as ctk
import os
import webbrowser
from db.users_db import authenticate_user
from control.otp import generate_and_send_otp, verify_otp
from control.webcam_intruder import register_attempt
from logs.logger import log_event

class LoginPage:
    def __init__(self, app, on_success):
        self.app = app
        self.on_success = on_success
        self.frame = ctk.CTkFrame(app)
        self.frame.pack(expand=True, fill='both')
        self.build()

    def build(self):
        self.user_entry = ctk.CTkEntry(self.frame, placeholder_text="Username")
        self.user_entry.pack(pady=10)

        self.pwd_entry = ctk.CTkEntry(self.frame, placeholder_text="Password", show='*')
        self.pwd_entry.pack(pady=10)

        self.login_btn = ctk.CTkButton(self.frame, text="Login", command=self.login)
        self.login_btn.pack(pady=10)

        self.info_btn = ctk.CTkButton(self.frame, text="📘 Project Info", command=self.open_project_info)
        self.info_btn.pack(pady=10)

        self.status = ctk.CTkLabel(self.frame, text="")
        self.status.pack()

    def login(self):
        user = self.user_entry.get()
        pwd = self.pwd_entry.get()
        if authenticate_user(user, pwd):
            generate_and_send_otp(user)
            self.ask_otp(user)
        else:
            register_attempt(user)
            self.status.configure(text="Invalid credentials.")

    def ask_otp(self, user):
        self.status.configure(text="Enter OTP sent to your email:")
        self.otp_entry = ctk.CTkEntry(self.frame, placeholder_text="OTP")
        self.otp_entry.pack(pady=10)

        self.verify_btn = ctk.CTkButton(self.frame, text="Verify OTP", command=lambda: self.verify(user))
        self.verify_btn.pack(pady=10)

    def verify(self, user):
        otp = self.otp_entry.get()
        if verify_otp(user, otp):
            log_event(user, 'Login Success', 'OTP')
            self.frame.destroy()
            role = 'admin' if user == 'admin' else 'user'
            self.on_success(role, user)
        else:
            register_attempt(user)
            self.status.configure(text="OTP invalid or expired.")

    def open_project_info(self):
        path = os.path.abspath("project_info.html")
        webbrowser.open_new(f"file://{path}")
