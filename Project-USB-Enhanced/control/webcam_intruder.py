# control/webcam_intruder.py

import cv2
import os
from datetime import datetime
from control.emailer import send_intruder_email

login_failures = {}

def register_attempt(username):
    # Count attempts
    login_failures[username] = login_failures.get(username, 0) + 1

    print(f"[!] Failed attempts for {username}: {login_failures[username]}")

    if login_failures[username] >= 3:
        # Start webcam capture
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Webcam not accessible.")
            return

        ret, frame = cap.read()
        cap.release()

        if ret:
            os.makedirs("intruder_logs", exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            fname = f"{username}_{timestamp}.jpg"
            fpath = os.path.join("intruder_logs", fname)
            cv2.imwrite(fpath, frame)
            print(f"📷 Intruder image saved: {fpath}")

            # Send email
            send_intruder_email(username, fpath)
        else:
            print("❌ Failed to capture image.")
