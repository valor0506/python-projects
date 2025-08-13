
import customtkinter as ctk
from control.usb_control import set_usb_state, get_usb_status
from logs.logger import log_event

class AdminPage(ctk.CTkFrame):
    def __init__(self, master, username):
        super().__init__(master)
        self.master = master
        self.username = username
        self.pack(expand=True, fill='both')
        self.build_ui()

    def build_ui(self):
        ctk.CTkLabel(self, text=f"Welcome Admin: {self.username}", font=('Arial', 20)).pack(pady=20)

        self.status_label = ctk.CTkLabel(self, text=f"USB Status: {get_usb_status()}")
        self.status_label.pack(pady=10)

        ctk.CTkButton(self, text="Enable USB", command=self.enable_usb).pack(pady=10)
        ctk.CTkButton(self, text="Disable USB", command=self.disable_usb).pack(pady=10)

        ctk.CTkButton(self, text="Exit", command=self.master.destroy).pack(pady=20)

    def enable_usb(self):
        set_usb_state(True)
        log_event(self.username, "Enabled USB", "Admin Action")
        self.status_label.configure(text=f"USB Status: {get_usb_status()}")

    def disable_usb(self):
        set_usb_state(False)
        log_event(self.username, "Disabled USB", "Admin Action")
        self.status_label.configure(text=f"USB Status: {get_usb_status()}")
