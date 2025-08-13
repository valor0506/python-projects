import os
import platform

def is_device_online(ip):
    param = "-n" if platform.system().lower() == "windows" else "-c"
    response = os.system(f"ping {param} 1 {ip}")
    return response == 0
