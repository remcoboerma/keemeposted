import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
import os

def send_email_notification(to_email: str, subject: str, body: str):
    """Send email notification"""
    try:
        smtp_server = os.getenv("SMTP_SERVER")
        smtp_port = int(os.getenv("SMTP_PORT", 587))
        smtp_username = os.getenv("SMTP_USERNAME")
        smtp_password = os.getenv("SMTP_PASSWORD")
        
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = to_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        text = msg.as_string()
        server.sendmail(smtp_username, to_email, text)
        server.quit()
        
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_ntfy_notification(topic: str, message: str, title: str = None):
    """Send notification via NTFY"""
    try:
        ntfy_url = f"https://ntfy.sh/{topic}"
        payload = {
            "message": message
        }
        if title:
            payload["title"] = title
            
        response = requests.post(ntfy_url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending NTFY notification: {e}")
        return False

def send_webhook_notification(webhook_url: str, data: dict):
    """Send notification via webhook"""
    try:
        response = requests.post(webhook_url, json=data)
        return response.status_code in [200, 201, 204]
    except Exception as e:
        print(f"Error sending webhook notification: {e}")
        return False
