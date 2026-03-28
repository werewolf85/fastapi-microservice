import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from .config import settings
import logging

logger = logging.getLogger(__name__)

async def send_email_task(to: str, subject: str, body: str, html: bool = False):
    """Задача: отправить email"""
    try:
        msg = MIMEMultipart('alternative' if html else 'mixed')
        msg['Subject'] = subject
        msg['From'] = settings.DEFAULT_FROM_EMAIL
        msg['To'] = to

        if html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)

        return {"status": "sent", "to": to, "subject": subject}
    except Exception as e:
        logger.exception("Failed to send email")
        return {"status": "error", "error": str(e)}

async def generate_pdf_task(content: str, filename: str = "document.pdf"):
    """Задача: сгенерировать PDF"""
    try:
        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        text = p.beginText(40, 800)
        text.setFont("Helvetica", 12)
        for line in content.split('\n'):
            text.textLine(line)
        p.drawText(text)
        p.showPage()
        p.save()
        buffer.seek(0)
        # В реальном проекте сохраняем файл в S3/файловую систему
        # Здесь возвращаем размер
        size = len(buffer.getvalue())
        buffer.close()
        return {"status": "generated", "filename": filename, "size_bytes": size}
    except Exception as e:
        logger.exception("Failed to generate PDF")
        return {"status": "error", "error": str(e)}

# Маппинг типов задач на функции
TASK_HANDLERS = {
    "send_email": send_email_task,
    "generate_pdf": generate_pdf_task,
}

async def process_task(task_type: str, params: dict):
    """Обработка задачи по типу"""
    handler = TASK_HANDLERS.get(task_type)
    if not handler:
        return {"status": "error", "error": f"Unknown task type: {task_type}"}
    return await handler(**params)