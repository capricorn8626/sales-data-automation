"""Send sales report via SMTP with attachment."""

from __future__ import annotations

import logging
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("sales_pipeline")

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes"}

EMAIL_SENDER = os.getenv("EMAIL_SENDER", SMTP_USER)
EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "").split(",")
EMAIL_SUBJECT = os.getenv("EMAIL_SUBJECT", "Sales Report")
EMAIL_BODY = os.getenv("EMAIL_BODY", "Please find the attached sales report.")

DEFAULT_BODY = (
    "Hello,\n\n"
    "Please find the attached sales report for {report_date}.\n"
    "Report file: {report_name}\n\n"
    "Regards,\n"
    "Sales Automation Bot\n"
)

REPORT_PATH = Path(os.getenv("REPORT_PATH", "reports/sales_report.xlsx"))


def _validate_recipients(recipients: Iterable[str]) -> list[str]:
    return [email.strip() for email in recipients if email and email.strip()]


def _report_date_str(report_path: Path) -> str:
    try:
        timestamp = report_path.stat().st_mtime
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")
    except OSError:
        return datetime.now().strftime("%Y-%m-%d")


def _format_subject(subject: str, report_date: str) -> str:
    if "{report_date}" in subject:
        return subject.format(report_date=report_date)
    return f"{subject} - {report_date}"


def _format_body(body_template: str, report_date: str, report_name: str) -> str:
    if body_template.strip() in {"", "Please find the attached sales report."}:
        body_template = DEFAULT_BODY

    if "{report_date}" in body_template or "{report_name}" in body_template:
        return body_template.format(report_date=report_date, report_name=report_name)

    return body_template


def send_report_email(
    recipients: list[str] | None = None,
    report_path: Path | None = None,
) -> None:
    """Send the sales report as an email attachment.

    Args:
        recipients: List of recipient email addresses.
        report_path: Path to the sales_report.xlsx file.

    Raises:
        FileNotFoundError: If the report file does not exist.
        ValueError: If configuration is incomplete.
        Exception: For unexpected email errors.
    """
    try:
        recipients = _validate_recipients(recipients or EMAIL_RECIPIENTS)
        report_path = report_path or REPORT_PATH

        if not recipients:
            raise ValueError("No email recipients provided")
        if not SMTP_USER or not SMTP_PASSWORD or not EMAIL_SENDER:
            raise ValueError("SMTP credentials are not configured")
        if not report_path.exists():
            raise FileNotFoundError(f"Report not found: {report_path}")

        report_date = _report_date_str(report_path)
        msg = EmailMessage()
        msg["Subject"] = _format_subject(EMAIL_SUBJECT, report_date)
        msg["From"] = EMAIL_SENDER
        msg["To"] = ", ".join(recipients)
        msg.set_content(_format_body(EMAIL_BODY, report_date, report_path.name))

        attachment_data = report_path.read_bytes()
        msg.add_attachment(
            attachment_data,
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=report_path.name,
        )

        logger.info("Sending SMTP report to %s", msg["To"])

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            if SMTP_USE_TLS:
                server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)

        logger.info("Email sent successfully")
    except Exception:
        logger.exception("Failed to send sales report email")
        raise
