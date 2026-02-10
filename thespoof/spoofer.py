"""
Core email spoofing module.

Provides classes and functions to construct and send spoofed emails with full
control over all email headers and body content. This module demonstrates how
email protocols (SMTP) lack built-in sender verification, making it possible
to forge the 'From' header and other fields.

EDUCATIONAL PURPOSE ONLY - See project README for usage guidelines.
"""

import smtplib
import ssl
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.application import MIMEApplication
from email import encoders
from email.utils import formataddr, formatdate, make_msgid
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path

from thespoof.config import SpoofConfig


@dataclass
class SpoofedEmail:
    """
    Represents a spoofed email with full header and body control.

    This class demonstrates how every field in an email can be crafted
    independently, which is a fundamental vulnerability in the SMTP protocol.

    Attributes:
        from_address: The spoofed sender email address.
        from_name: The spoofed sender display name.
        to_addresses: List of recipient email addresses.
        subject: The email subject line.
        body_text: Plain-text body content.
        body_html: HTML body content (optional, creates multipart/alternative).
        cc: List of CC recipient email addresses.
        bcc: List of BCC recipient email addresses.
        reply_to: Reply-To address (can differ from From).
        return_path: Return-Path/envelope sender address.
        custom_headers: Dict of additional custom headers.
        priority: Email priority (1=High, 3=Normal, 5=Low).
        attachments: List of file paths to attach.
        message_id: Custom Message-ID header (auto-generated if not set).
        date: Custom Date header (auto-generated if not set).
        organization: Organization header value.
        x_mailer: X-Mailer header value.
    """

    # Required fields
    from_address: str
    to_addresses: list[str]
    subject: str
    body_text: str

    # Optional fields
    from_name: str = ""
    body_html: str = ""
    cc: list[str] = field(default_factory=list)
    bcc: list[str] = field(default_factory=list)
    reply_to: str = ""
    return_path: str = ""
    custom_headers: dict[str, str] = field(default_factory=dict)
    priority: Optional[int] = None
    attachments: list[str] = field(default_factory=list)
    message_id: str = ""
    date: str = ""
    organization: str = ""
    x_mailer: str = ""

    def build_message(self) -> MIMEMultipart:
        """
        Build the complete MIME message with all headers and body parts.

        Returns:
            MIMEMultipart: The fully constructed email message.

        Educational Note:
            This method shows how a MIME message is assembled. Notice that
            the 'From' header is simply a string - SMTP does not verify it
            matches the actual sending server or mailbox. This is why SPF,
            DKIM, and DMARC were created as additional verification layers.
        """
        # Create the root message
        if self.body_html:
            msg = MIMEMultipart("mixed")
            body_part = MIMEMultipart("alternative")
            body_part.attach(MIMEText(self.body_text, "plain", "utf-8"))
            body_part.attach(MIMEText(self.body_html, "html", "utf-8"))
            msg.attach(body_part)
        else:
            msg = MIMEMultipart("mixed")
            msg.attach(MIMEText(self.body_text, "plain", "utf-8"))

        # --- Core Headers ---
        if self.from_name:
            msg["From"] = formataddr((self.from_name, self.from_address))
        else:
            msg["From"] = self.from_address

        msg["To"] = ", ".join(self.to_addresses)
        msg["Subject"] = self.subject

        # --- CC / BCC ---
        if self.cc:
            msg["Cc"] = ", ".join(self.cc)
        # BCC recipients are NOT added to headers (that's how BCC works)
        # They are only included in the SMTP envelope (rcpt_to list)

        # --- Reply-To ---
        if self.reply_to:
            msg["Reply-To"] = self.reply_to

        # --- Return-Path ---
        if self.return_path:
            msg["Return-Path"] = self.return_path

        # --- Message-ID ---
        msg["Message-ID"] = self.message_id if self.message_id else make_msgid()

        # --- Date ---
        msg["Date"] = self.date if self.date else formatdate(localtime=True)

        # --- Priority ---
        if self.priority is not None:
            msg["X-Priority"] = str(self.priority)
            priority_map = {1: "urgent", 3: "normal", 5: "non-urgent"}
            if self.priority in priority_map:
                msg["Importance"] = priority_map[self.priority]

        # --- Organization ---
        if self.organization:
            msg["Organization"] = self.organization

        # --- X-Mailer ---
        if self.x_mailer:
            msg["X-Mailer"] = self.x_mailer

        # --- MIME Version ---
        msg["MIME-Version"] = "1.0"

        # --- Custom Headers ---
        for header_name, header_value in self.custom_headers.items():
            msg[header_name] = header_value

        # --- Attachments ---
        for filepath in self.attachments:
            self._attach_file(msg, filepath)

        return msg

    def _attach_file(self, msg: MIMEMultipart, filepath: str) -> None:
        """Attach a file to the email message."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Attachment not found: {filepath}")

        with open(path, "rb") as f:
            part = MIMEApplication(f.read(), Name=path.name)

        part["Content-Disposition"] = f'attachment; filename="{path.name}"'
        msg.attach(part)

    def get_all_recipients(self) -> list[str]:
        """
        Get the complete list of recipients (To + CC + BCC).

        Educational Note:
            In SMTP, all recipients (including BCC) must be specified in
            the envelope (RCPT TO commands), but BCC addresses are stripped
            from the message headers before delivery.
        """
        return self.to_addresses + self.cc + self.bcc

    def preview(self) -> str:
        """
        Generate a human-readable preview of the email.

        Returns:
            str: Formatted preview of all email fields.
        """
        lines = []
        lines.append("=" * 60)
        lines.append("  EMAIL PREVIEW (Educational Demonstration)")
        lines.append("=" * 60)
        lines.append(f"  From:         {self.from_name} <{self.from_address}>" if self.from_name else f"  From:         {self.from_address}")
        lines.append(f"  To:           {', '.join(self.to_addresses)}")
        if self.cc:
            lines.append(f"  CC:           {', '.join(self.cc)}")
        if self.bcc:
            lines.append(f"  BCC:          {', '.join(self.bcc)}")
        lines.append(f"  Subject:      {self.subject}")
        if self.reply_to:
            lines.append(f"  Reply-To:     {self.reply_to}")
        if self.return_path:
            lines.append(f"  Return-Path:  {self.return_path}")
        if self.priority:
            priority_labels = {1: "High", 3: "Normal", 5: "Low"}
            lines.append(f"  Priority:     {priority_labels.get(self.priority, str(self.priority))}")
        if self.organization:
            lines.append(f"  Organization: {self.organization}")
        if self.x_mailer:
            lines.append(f"  X-Mailer:     {self.x_mailer}")
        if self.custom_headers:
            for k, v in self.custom_headers.items():
                lines.append(f"  {k}: {v}")
        if self.attachments:
            lines.append(f"  Attachments:  {', '.join(self.attachments)}")
        lines.append("-" * 60)
        lines.append("  Body (Plain Text):")
        lines.append("")
        for line in self.body_text.split("\n"):
            lines.append(f"    {line}")
        if self.body_html:
            lines.append("")
            lines.append("  Body (HTML): [HTML content included]")
        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)


def send_spoofed_email(
    email: SpoofedEmail,
    config: SpoofConfig,
    dry_run: bool = False,
) -> dict:
    """
    Send a spoofed email through an SMTP server.

    Args:
        email: The SpoofedEmail object containing all email data.
        config: SMTP server configuration.
        dry_run: If True, build and preview the email without sending.

    Returns:
        dict: Result with keys 'success' (bool), 'message' (str),
              and optionally 'raw_message' (str) for dry runs.

    Educational Note:
        This function demonstrates the SMTP transaction:
        1. Connect to an SMTP server
        2. Optionally upgrade to TLS (STARTTLS) or use implicit TLS
        3. Authenticate (if credentials provided)
        4. Send MAIL FROM (envelope sender - can differ from From header!)
        5. Send RCPT TO (all recipients including BCC)
        6. Send the DATA (the full message with headers)

        Notice: The MAIL FROM in step 4 does not need to match the
        'From' header in step 6. This disconnect is the root cause
        of email spoofing.
    """
    msg = email.build_message()

    if dry_run:
        return {
            "success": True,
            "message": "Dry run - email not sent. Preview generated.",
            "raw_message": msg.as_string(),
            "preview": email.preview(),
        }

    # Determine envelope sender
    envelope_sender = email.return_path or email.from_address
    all_recipients = email.get_all_recipients()

    if not all_recipients:
        return {"success": False, "message": "No recipients specified."}

    try:
        if config.use_ssl:
            # Implicit TLS (port 465 typically)
            context = ssl.create_default_context()
            if config.skip_ssl_verify:
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
            server = smtplib.SMTP_SSL(
                config.smtp_host, config.smtp_port, context=context, timeout=config.timeout
            )
        else:
            # Plain or STARTTLS
            server = smtplib.SMTP(config.smtp_host, config.smtp_port, timeout=config.timeout)
            if config.use_starttls:
                context = ssl.create_default_context()
                if config.skip_ssl_verify:
                    context.check_hostname = False
                    context.verify_mode = ssl.CERT_NONE
                server.starttls(context=context)

        server.ehlo_or_helo_if_needed()

        # Authenticate if credentials are provided
        if config.smtp_username and config.smtp_password:
            server.login(config.smtp_username, config.smtp_password)

        # Send the email
        # Note: sendmail takes the envelope sender and recipients separately
        # from the message headers - this is the spoofing mechanism
        server.sendmail(envelope_sender, all_recipients, msg.as_string())
        server.quit()

        return {
            "success": True,
            "message": f"Email sent successfully to {len(all_recipients)} recipient(s).",
        }

    except smtplib.SMTPAuthenticationError as e:
        return {"success": False, "message": f"SMTP Authentication failed: {e}"}
    except smtplib.SMTPRecipientsRefused as e:
        return {"success": False, "message": f"Recipients refused: {e}"}
    except smtplib.SMTPException as e:
        return {"success": False, "message": f"SMTP error: {e}"}
    except ConnectionRefusedError:
        return {"success": False, "message": f"Connection refused to {config.smtp_host}:{config.smtp_port}"}
    except TimeoutError:
        return {"success": False, "message": f"Connection timed out to {config.smtp_host}:{config.smtp_port}"}
    except Exception as e:
        return {"success": False, "message": f"Unexpected error: {e}"}
