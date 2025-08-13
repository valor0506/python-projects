# usb_test.py
import winreg

def get_usb_state():
    key = winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE,
        r"SYSTEM\CurrentControlSet\Services\USBSTOR",
        0,
        winreg.KEY_READ
    )
    val, _ = winreg.QueryValueEx(key, "Start")
    winreg.CloseKey(key)
    return "ENABLED" if val == 3 else "DISABLED"

def set_usb_state(enable: bool):
    key = winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE,
        r"SYSTEM\CurrentControlSet\Services\USBSTOR",
        0,
        winreg.KEY_SET_VALUE
    )
    winreg.SetValueEx(key, "Start", 0, winreg.REG_DWORD, 3 if enable else 4)
    winreg.CloseKey(key)

# Toggle ON
set_usb_state(True)
print("USB Enabled.")
print("Current status:", get_usb_state())
