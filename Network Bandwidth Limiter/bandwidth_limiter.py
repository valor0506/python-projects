import os

def limit_bandwidth(device_ip, rate_limit):
    # Assuming interface 'eth0' is being used; modify if needed
    command = f"sudo tc qdisc add dev eth0 root handle 1: htb default 30 && " \
              f"sudo tc class add dev eth0 parent 1: classid 1:1 htb rate {rate_limit}kbit && " \
              f"sudo tc filter add dev eth0 protocol ip parent 1:0 prio 1 u32 match ip dst {device_ip} flowid 1:1"
    os.system(command)

def remove_bandwidth_limit():
    os.system("sudo tc qdisc del dev eth0 root")
