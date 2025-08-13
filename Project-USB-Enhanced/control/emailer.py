# control/emailer.py

import smtplib
import os
from email.message import EmailMessage
from config.email_loader import load_email_config

config = load_email_config()

def send_intruder_email(username, image_path):
    try:
        msg = EmailMessage()
        msg["Subject"] = f"[SECURITY ALERT] Intruder Detected for {username}"
        msg["From"] = config["sender_email"]
        msg["To"] = config["sender_email"]  # Send to yourself

        msg.set_content(f"Intruder attempt detected for user: {username}.\n\nSee attached image.")

        with open(image_path, "rb") as f:
            img_data = f.read()
            msg.add_attachment(img_data, maintype='image', subtype='jpeg', filename=os.path.basename(image_path))

        with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
            server.starttls()
            server.login(config["sender_email"], config["sender_password"])
            server.send_message(msg)

        print(f"📧 Intruder email sent with attachment: {image_path}")

    except Exception as e:
        print("❌ Failed to send intruder email:", e)
