"""Email service"""
import logging

logger = logging.getLogger(__name__)


def send_email(email: str, subject: str, message: str):
    """Send email notification"""
    logger.info(f"Sending email to {email} with subject: {subject}")
    # TODO: Implement email sending logic
    pass
