import imaplib
import email
import os
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("GMAIL_EMAIL")
PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

app = FastAPI(title="Email Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/emails")
def fetch_emails(
    range: str = "all",
    from_date: str | None = None,
    to_date: str | None = None,
    limit: int = 50
):
    """
    range: all, today, 1d, 7d, 30d, custom
    from_date & to_date: YYYY-MM-DD
    """

    if not EMAIL or not PASSWORD:
        return {"error": "Gmail credentials not loaded"}

    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    # Build IMAP search
    if range == "today":
        date = datetime.now().strftime("%d-%b-%Y")
        _, data = mail.search(None, f'(ON "{date}")')

    elif range == "1d":
        date = (datetime.now() - timedelta(days=1)).strftime("%d-%b-%Y")
        _, data = mail.search(None, f'(SINCE "{date}")')

    elif range == "7d":
        date = (datetime.now() - timedelta(days=7)).strftime("%d-%b-%Y")
        _, data = mail.search(None, f'(SINCE "{date}")')

    elif range == "30d":
        date = (datetime.now() - timedelta(days=30)).strftime("%d-%b-%Y")
        _, data = mail.search(None, f'(SINCE "{date}")')

    elif range == "custom" and from_date and to_date:
        since = datetime.strptime(from_date, "%Y-%m-%d").strftime("%d-%b-%Y")
        before = (
            datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)
        ).strftime("%d-%b-%Y")
        _, data = mail.search(None, f'(SINCE "{since}" BEFORE "{before}")')

    else:
        _, data = mail.search(None, "ALL")

    mail_ids = data[0].split()

    # Apply limit safely (latest emails)
    mail_ids = mail_ids[-limit:]

    emails = []

    for i in reversed(mail_ids):
        _, msg_data = mail.fetch(i, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        emails.append({
            "from": msg.get("from"),
            "subject": msg.get("subject"),
            "date": msg.get("date")
        })

    mail.logout()
    return emails
