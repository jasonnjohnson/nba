import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from apscheduler.schedulers.blocking import BlockingScheduler
from stats_fetcher import get_top_nba_leaders

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "jason.johnson1@gmail.com")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD", "sqwc xlbm rccy porh")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", "jason.johnson1@gmail.com")

def build_html_email(leaders_dict: dict) -> str:
    today_str = datetime.now().strftime("%B %d, %Y")
    sections = [f"<h2>NBA Daily Stat Leaders — {today_str}</h2>"]

    for category, df in leaders_dict.items():
        html_table = df.to_html(border=1, justify="left")
        sections.append(f"<h3>{category}</h3>{html_table}")

    return "\n".join(sections)

def send_daily_email():
    print(f"[{datetime.now()}] Fetching NBA stats and sending daily digest...")
    leaders = get_top_nba_leaders(top_n=5)
    html_body = build_html_email(leaders)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Daily NBA Leaders Summary ({datetime.now().strftime('%m/%d/%Y')})"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())

    print("Daily NBA digest sent successfully.")
    printflush=True  # Ensure immediate output to console

if __name__ == "__main__":
    # Schedule to run every day at 8:00 AM local system time
    scheduler = BlockingScheduler()
    scheduler.add_job(send_daily_email, "cron", hour=7, minute=00)
    print("Scheduler active. Waiting for 8:00 AM daily trigger...")
    print(flush=True)  # Ensure immediate output to console
    scheduler.start()
