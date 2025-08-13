

import tkinter as tk
import customtkinter as ctk
from gui.login_page import LoginPage
from gui.admin_page import AdminPage

def on_login(role, username):
    for widget in root.winfo_children():
        widget.destroy()

    if role == 'admin':
        AdminPage(root, username)
    else:
        show_user_dashboard(username)

def show_user_dashboard(username):
    frame = ctk.CTkFrame(root)
    frame.pack(expand=True, fill='both')
    ctk.CTkLabel(frame, text=f"Welcome {username}", font=('Arial', 20)).pack(pady=20)
    ctk.CTkLabel(frame, text="User Dashboard - Under Construction").pack(pady=10)
    ctk.CTkButton(frame, text="Exit", command=root.destroy).pack(pady=20)

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    root.title("USB Access Control")
    root.geometry("500x400")

    login_page = LoginPage(root, on_login)

    root.mainloop()
