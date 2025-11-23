import logging
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from typing import Optional, List, Dict, Any
from settings import settings


logger = logging.getLogger(__name__)


class EmailClient:
    def __init__(self):
        self.config = ConnectionConfig(
            MAIL_USERNAME=settings.MAIL_USERNAME,
            MAIL_PASSWORD=settings.MAIL_PASSWORD,
            MAIL_FROM=settings.MAIL_FROM,
            MAIL_PORT=settings.MAIL_PORT,
            MAIL_SERVER=settings.MAIL_SERVER,
            MAIL_STARTTLS=settings.MAIL_STARTTLS,
            MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
            USE_CREDENTIALS=settings.USE_CREDENTIALS,
            VALIDATE_CERTS=settings.VALIDATE_CERTS,
            TEMPLATE_FOLDER=settings.TEMPLATE_FOLDER
        )
        self.fastmail = FastMail(self.config)


    async def send_email(
        self,
        recipients: List[str],
        subject: str,
        body: Optional[str] = None,
        cc: Optional[List[str]] = None,
        template_name: Optional[str] = None,
        template_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Send email using FastMail.
        
        Args:
            recipients: List of email recipients
            subject: Email subject
            body: Email body content
            cc: Optional list of CC recipients
            template_name: Optional template name for HTML emails
            template_data: Optional template data for HTML emails
        
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        try:
            # Create message schema
            message = MessageSchema(
                subject=subject,
                recipients=recipients,
                cc=cc or [],
                template_body=template_data if template_name else None,
                body=body if not template_name else None,
                subtype="html" if template_name else "plain"
            )

            # Send email
            if template_name:
                await self.fastmail.send_message(message, template_name=template_name)
            else:
                await self.fastmail.send_message(message)

            logger.info(f"Email sent successfully to {', '.join(recipients)}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False