import tkinter as tk
from tkinter import ttk
from network_scan import scan_network
from bandwidth_limiter import limit_bandwidth, remove_bandwidth_limit
from device_monitor import is_device_online

class NetworkBandwidthLimiterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Bandwidth Limiter")

        self.devices = []
        self.create_widgets()
        self.refresh_network_devices()

        
        self.update_device_status()

    def create_widgets(self):
        self.mainframe = ttk.Frame(self.root, padding="10 10 10 10")
        self.mainframe.grid(column=0, row=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Device List Heading
        self.tree = ttk.Treeview(self.mainframe, columns=("IP", "MAC", "Hostname", "Status", "Connection"), show="headings")
        self.tree.heading("IP", text="IP Address")
        self.tree.heading("MAC", text="MAC Address")
        self.tree.heading("Hostname", text="Device Name")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Connection", text="Connection Type")

        self.tree.grid(column=0, row=0, columnspan=5, sticky="nsew")

        # Add Scrollbar
        scrollbar = ttk.Scrollbar(self.mainframe, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(column=5, row=0, sticky="ns")

        ttk.Button(self.mainframe, text="Refresh", command=self.refresh_network_devices).grid(column=0, row=1, sticky=tk.W)

        # Bandwidth Limiter Frame
        self.limit_frame = ttk.Frame(self.mainframe, padding="10 10 10 10")
        self.limit_frame.grid(column=0, row=2, columnspan=4, sticky="nsew")

        ttk.Label(self.limit_frame, text="Device IP:").grid(column=0, row=0, sticky=tk.W)
        self.ip_entry = ttk.Entry(self.limit_frame)
        self.ip_entry.grid(column=1, row=0, sticky=(tk.W, tk.E))

        ttk.Label(self.limit_frame, text="Rate Limit (kbit/s):").grid(column=0, row=1, sticky=tk.W)
        self.rate_entry = ttk.Entry(self.limit_frame)
        self.rate_entry.grid(column=1, row=1, sticky=(tk.W, tk.E))

        ttk.Button(self.limit_frame, text="Set Limit", command=self.set_limit).grid(column=0, row=2, sticky=tk.W)
        ttk.Button(self.limit_frame, text="Remove Limit", command=self.remove_limit).grid(column=1, row=2, sticky=tk.W)

    def refresh_network_devices(self):
        # Assign the result of the scan to self.devices
        self.devices = scan_network()  # This should return a list (empty or with devices)
        
        if self.devices is None:  # Just in case scan_network returns None, fallback to an empty list
            self.devices = []
            
        self.display_devices()  # Call display_devices to update the GUI

    def display_devices(self):
        # Clear the existing tree items
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not self.devices:
            print("No devices found")  # Optional logging for debugging

        for device in self.devices:
            ip = device.get("ip", "N/A")
            mac = device.get("mac", "N/A")
            hostname = device.get("hostname", "Unknown")
            status = device.get("status", "Unknown")
            connection = device.get("connection", "Unknown")
            
            # Insert device info into the Treeview
            self.tree.insert("", "end", values=(ip, mac, hostname, status, connection))

    def update_device_status(self):
        for device in self.devices:
            device["status"] = "Online" if is_device_online(device["ip"]) else "Offline"

        self.display_devices()
        self.root.after(5000, self.update_device_status)  # Update every 5 seconds

    def set_limit(self):
        ip = self.ip_entry.get()
        rate = self.rate_entry.get()
        if ip and rate:
            limit_bandwidth(ip, rate)

    def remove_limit(self):
        remove_bandwidth_limit()
