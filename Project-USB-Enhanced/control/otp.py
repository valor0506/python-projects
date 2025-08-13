# control/otp.py

import random
import smtplib
from email.message import EmailMessage
from config.email_loader import load_email_config

# Store OTPs temporarily in memory
otp_store = {}

# Load email config from JSON
config = load_email_config()

def generate_otp():
    """Generate a 6-digit random OTP"""
    return str(random.randint(100000, 999999))

def generate_and_send_otp(username):
    otp = generate_otp()
    otp_store[username] = otp

    # Compose email
    msg = EmailMessage()
    msg["Subject"] = "Your OTP for USB Access"
    msg["From"] = config["sender_email"]
    msg["To"] = get_user_email(username)
    msg.set_content(f"Hello {username}, your OTP is {otp}")

    try:
        with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
            server.starttls()
            server.login(config["sender_email"], config["sender_password"])
            server.send_message(msg)
        print(f"📧 OTP sent to {msg['To']}")
    except Exception as e:
        print("❌ Failed to send OTP email:", e)

def verify_otp(username, otp):
    return otp_store.get(username) == otp

def get_user_email(username):
    # Hardcoded user-email mapping (or you can link to DB)
    emails = {
        "admin": config["sender_email"],
    }
    return emails.get(username, config["sender_email"])
