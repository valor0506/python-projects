from scapy.all import ARP, Ether, srp
import socket
import psutil # type: ignore

def get_active_interface():
    addrs = psutil.net_if_addrs()
    for iface, addr in addrs.items():
        for a in addr:
            if a.family == psutil.AF_INET and iface.startswith("eth"):  # Scanning Ethernet interface
                print(f"Active interface detected: {iface}")
                return iface
    return None

def scan_network(ip_range="192.168.224.0/24"):
    devices = []
    arp_request = ARP(pdst=ip_range)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp_request
    result = srp(packet, timeout=3, verbose=1)[0]  # Verbose for debugging

    print(f"Scanning {ip_range}...")

    for sent, received in result:
        try:
            hostname = socket.gethostbyaddr(received.psrc)[0]
        except socket.herror:
            hostname = "Unknown"

        device_info = {
            "ip": received.psrc,
            "mac": received.hwsrc,
            "hostname": hostname,
            "status": "Online",
            "connection": "Unknown"
        }
        devices.append(device_info)

    print(f"Total devices found: {len(devices)}")
    return devices  # Ensure an empty list is returned if no devices are found


if __name__ == "__main__":
    # Detect the active interface
    active_interface = get_active_interface()

    if active_interface:
        # Modify the IP range based on your active interface
        scan_network(ip_range="192.168.0.0/24")  # Adjust IP range accordingly
    else:
        print("No active Ethernet interface detected.")
