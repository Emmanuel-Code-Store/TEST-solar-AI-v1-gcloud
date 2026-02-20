import smtplib
from email.mime.text import MIMEText
from fastapi import HTTPException
from config.settings import settings
from database.models import HistoricalAnalysis
from sqlalchemy.orm import Session

def send_classification_result_email(email: str, user_id: int, db: Session):
    try:
        last_result = db.query(HistoricalAnalysis).filter(HistoricalAnalysis.user_id == user_id).order_by(HistoricalAnalysis.date.desc()).first()
        if not last_result:
            raise HTTPException(status_code=404, detail="No classification results found")

        message = MIMEText(f"Your latest classification result: {last_result.predicted_class} (Confidence: {last_result.confidence})")
        message["Subject"] = "Solar Panel Classification Result"
        message["From"] = settings.SMTP_USER
        message["To"] = email

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.sendmail(settings.SMTP_USER, email, message.as_string())

        return {"message": "Result sent!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")