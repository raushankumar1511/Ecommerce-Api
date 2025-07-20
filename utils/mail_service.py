from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import logging

logger = logging.getLogger("django")


class EmailService:
    @staticmethod
    def send_mail(
        subject: str,
        recipient_list: list[str],
        plain_message="",
        html_message="",
        from_email: str = None,
        attachments: list[tuple[str, bytes, str]] = None,
        bcc: list[str] = None,
        cc: list[str] = None,
        fail_silently: bool = True,
    ) -> bool:
        """
        Send an email using Django's EmailMessage class.

        Args:
            subject (str): Subject of the email.
            message (str): Body of the email (plain text or HTML).
            recipient_list (list[str]): List of recipient email addresses.
            from_email (str): Sender's email address. Uses DEFAULT_FROM_EMAIL if not provided.
            attachments (list[tuple[str, bytes, str]]): List of files as (filename, content, mimetype).
            bcc (list[str]): List of BCC email addresses.
            cc (list[str]): List of CC email addresses.
            fail_silently (bool): If True, suppresses exceptions if sending fails.

        Returns:
            bool: True if the email was sent successfully, False otherwise.

        Raises:
            ValueError: If required fields are missing or attachments are improperly formatted.
        """

        try:
            email_message = EmailMultiAlternatives(
                subject=subject.strip(),
                body=plain_message,
                from_email=from_email or settings.DEFAULT_FROM_EMAIL,
                to=recipient_list,
                bcc=bcc or [],
                cc=cc or [],
            )

            if html_message:
                email_message.attach_alternative(html_message, "text/html")

            if attachments:
                for attachment in attachments:
                    if not isinstance(attachment, tuple) or len(attachment) != 3:
                        raise ValueError(
                            "Each attachment must be a tuple: (filename, content, mimetype)."
                        )
                    filename, content, mimetype = attachment
                    email_message.attach(filename, content, mimetype)

            email_message.send(fail_silently=fail_silently)
            logger.info(f"Email sent successfully to: {', '.join(recipient_list)}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            if not fail_silently:
                raise
            return False
