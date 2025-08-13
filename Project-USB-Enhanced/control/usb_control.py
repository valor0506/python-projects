

import winreg
import subprocess
import time

def set_usb_state(enable: bool):
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\USBSTOR",
            0, winreg.KEY_SET_VALUE
        )
        winreg.SetValueEx(key, "Start", 0, winreg.REG_DWORD, 3 if enable else 4)
        winreg.CloseKey(key)

        if enable:
            restart_usb_devices()
        else:
            eject_all_removable_drives()

        print(f"USB {'Enabled' if enable else 'Disabled'}.")
    except PermissionError:
        print("❌ Permission denied. Please run as administrator.")

def get_usb_status():
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Services\USBSTOR",
            0, winreg.KEY_READ
        )
        value, _ = winreg.QueryValueEx(key, "Start")
        winreg.CloseKey(key)
        return "ENABLED" if value == 3 else "DISABLED"
    except Exception as e:
        return f"UNKNOWN ({str(e)})"

def restart_usb_devices():
    try:
        print("Scanning for new hardware.")
        subprocess.run(["devcon", "rescan"], check=True)
        time.sleep(1)

        assign_drive_letters()
        print("USB Enabled and drive letters assigned.")
    except Exception as e:
        print("❌ Failed to restart USB devices:", e)

def assign_drive_letters():
    try:
        script = r"""
        $vols = Get-Partition | Where-Object { $_.AccessPaths.Count -eq 0 }
        $letters = 69..90 | ForEach-Object { [char]$_ }  # E to Z
        foreach ($vol in $vols) {
            foreach ($letter in $letters) {
                if (-not (Get-Volume -DriveLetter $letter -ErrorAction SilentlyContinue)) {
                    Add-PartitionAccessPath -DiskNumber $vol.DiskNumber -PartitionNumber $vol.PartitionNumber -AccessPath "$($letter):\"
                    break
                }
            }
        }
        """
        subprocess.run(["powershell", "-Command", script], check=True)
    except Exception as e:
        print("❌ Failed assigning drive letters:", e)

def eject_all_removable_drives():
    try:
        script = "Get-WmiObject Win32_Volume | Where-Object { $_.DriveType -eq 2 } | ForEach-Object { $_.Dismount($false, $false) }"
        subprocess.run(["powershell", "-Command", script], check=True)
        print("USB Disabled.")
    except Exception as e:
        print("❌ Failed to eject drives:", e)
