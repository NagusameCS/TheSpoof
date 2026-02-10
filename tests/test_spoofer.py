"""
Tests for TheSpoof core functionality.
"""

import json
import tempfile
from pathlib import Path

import pytest

from thespoof.spoofer import SpoofedEmail, send_spoofed_email
from thespoof.config import SpoofConfig
from thespoof.templates import ALL_TEMPLATES, list_templates, get_template


# ─── SpoofedEmail Tests ─────────────────────────────────────────────


class TestSpoofedEmail:
    """Tests for the SpoofedEmail dataclass."""

    def _basic_email(self, **overrides):
        defaults = {
            "from_address": "sender@example.com",
            "to_addresses": ["recipient@example.com"],
            "subject": "Test Subject",
            "body_text": "Test body content.",
        }
        defaults.update(overrides)
        return SpoofedEmail(**defaults)

    def test_basic_construction(self):
        email = self._basic_email()
        assert email.from_address == "sender@example.com"
        assert email.to_addresses == ["recipient@example.com"]
        assert email.subject == "Test Subject"
        assert email.body_text == "Test body content."

    def test_build_message_basic(self):
        email = self._basic_email()
        msg = email.build_message()
        assert msg["From"] == "sender@example.com"
        assert msg["To"] == "recipient@example.com"
        assert msg["Subject"] == "Test Subject"

    def test_build_message_with_from_name(self):
        email = self._basic_email(from_name="John Doe")
        msg = email.build_message()
        assert "John Doe" in msg["From"]
        assert "sender@example.com" in msg["From"]

    def test_build_message_with_cc(self):
        email = self._basic_email(cc=["cc1@example.com", "cc2@example.com"])
        msg = email.build_message()
        assert "cc1@example.com" in msg["Cc"]
        assert "cc2@example.com" in msg["Cc"]

    def test_bcc_not_in_headers(self):
        email = self._basic_email(bcc=["hidden@example.com"])
        msg = email.build_message()
        # BCC should NOT appear in message headers
        assert msg["Bcc"] is None

    def test_build_message_with_reply_to(self):
        email = self._basic_email(reply_to="replies@example.com")
        msg = email.build_message()
        assert msg["Reply-To"] == "replies@example.com"

    def test_build_message_with_return_path(self):
        email = self._basic_email(return_path="bounce@example.com")
        msg = email.build_message()
        assert msg["Return-Path"] == "bounce@example.com"

    def test_build_message_with_priority(self):
        email = self._basic_email(priority=1)
        msg = email.build_message()
        assert msg["X-Priority"] == "1"
        assert msg["Importance"] == "urgent"

    def test_build_message_with_custom_headers(self):
        email = self._basic_email(custom_headers={"X-Custom": "value123"})
        msg = email.build_message()
        assert msg["X-Custom"] == "value123"

    def test_build_message_with_organization(self):
        email = self._basic_email(organization="Test Corp")
        msg = email.build_message()
        assert msg["Organization"] == "Test Corp"

    def test_build_message_with_x_mailer(self):
        email = self._basic_email(x_mailer="TestMailer 1.0")
        msg = email.build_message()
        assert msg["X-Mailer"] == "TestMailer 1.0"

    def test_build_message_html_multipart(self):
        email = self._basic_email(
            body_html="<p>HTML content</p>"
        )
        msg = email.build_message()
        # Should be multipart/mixed with multipart/alternative inside
        assert msg.get_content_type() == "multipart/mixed"

    def test_build_message_has_message_id(self):
        email = self._basic_email()
        msg = email.build_message()
        assert msg["Message-ID"] is not None
        assert "@" in msg["Message-ID"]

    def test_build_message_custom_message_id(self):
        email = self._basic_email(message_id="<custom@example.com>")
        msg = email.build_message()
        assert msg["Message-ID"] == "<custom@example.com>"

    def test_build_message_has_date(self):
        email = self._basic_email()
        msg = email.build_message()
        assert msg["Date"] is not None

    def test_build_message_has_mime_version(self):
        email = self._basic_email()
        msg = email.build_message()
        assert msg["MIME-Version"] == "1.0"

    def test_get_all_recipients(self):
        email = self._basic_email(
            to_addresses=["to@example.com"],
            cc=["cc@example.com"],
            bcc=["bcc@example.com"],
        )
        recipients = email.get_all_recipients()
        assert "to@example.com" in recipients
        assert "cc@example.com" in recipients
        assert "bcc@example.com" in recipients
        assert len(recipients) == 3

    def test_preview_contains_fields(self):
        email = self._basic_email(
            from_name="Test Sender",
            cc=["cc@example.com"],
            bcc=["bcc@example.com"],
            reply_to="reply@example.com",
            priority=1,
        )
        preview = email.preview()
        assert "Test Sender" in preview
        assert "sender@example.com" in preview
        assert "recipient@example.com" in preview
        assert "cc@example.com" in preview
        assert "bcc@example.com" in preview
        assert "reply@example.com" in preview
        assert "Test Subject" in preview
        assert "Test body content." in preview

    def test_multiple_recipients(self):
        email = self._basic_email(
            to_addresses=["a@example.com", "b@example.com"]
        )
        msg = email.build_message()
        assert "a@example.com" in msg["To"]
        assert "b@example.com" in msg["To"]

    def test_attachment_file_not_found(self):
        email = self._basic_email(attachments=["/nonexistent/file.txt"])
        with pytest.raises(FileNotFoundError):
            email.build_message()

    def test_attachment_success(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b"test attachment content")
            f.flush()
            email = self._basic_email(attachments=[f.name])
            msg = email.build_message()
            # Should have the attachment as a payload
            payloads = msg.get_payload()
            assert len(payloads) >= 2  # body + attachment


# ─── send_spoofed_email Tests ───────────────────────────────────────


class TestSendSpoofedEmail:
    """Tests for the send_spoofed_email function."""

    def _basic_email(self):
        return SpoofedEmail(
            from_address="sender@example.com",
            to_addresses=["recipient@example.com"],
            subject="Test",
            body_text="Body",
        )

    def _basic_config(self):
        return SpoofConfig(smtp_host="localhost", smtp_port=25)

    def test_dry_run_success(self):
        result = send_spoofed_email(
            self._basic_email(), self._basic_config(), dry_run=True
        )
        assert result["success"] is True
        assert "Dry run" in result["message"]
        assert "raw_message" in result
        assert "preview" in result

    def test_dry_run_contains_headers(self):
        result = send_spoofed_email(
            self._basic_email(), self._basic_config(), dry_run=True
        )
        raw = result["raw_message"]
        assert "From: sender@example.com" in raw
        assert "To: recipient@example.com" in raw
        assert "Subject: Test" in raw

    def test_no_recipients_error(self):
        email = SpoofedEmail(
            from_address="sender@example.com",
            to_addresses=[],
            subject="Test",
            body_text="Body",
        )
        result = send_spoofed_email(email, self._basic_config())
        assert result["success"] is False
        assert "No recipients" in result["message"]

    def test_connection_refused(self):
        """Test that connection to non-existent server fails gracefully."""
        config = SpoofConfig(smtp_host="127.0.0.1", smtp_port=59999, timeout=2)
        result = send_spoofed_email(self._basic_email(), config)
        assert result["success"] is False


# ─── SpoofConfig Tests ──────────────────────────────────────────────


class TestSpoofConfig:
    """Tests for the SpoofConfig class."""

    def test_default_values(self):
        config = SpoofConfig()
        assert config.smtp_host == "localhost"
        assert config.smtp_port == 25
        assert config.use_ssl is False
        assert config.use_starttls is False
        assert config.timeout == 30

    def test_from_env(self, monkeypatch):
        monkeypatch.setenv("THESPOOF_SMTP_HOST", "mail.test.com")
        monkeypatch.setenv("THESPOOF_SMTP_PORT", "587")
        monkeypatch.setenv("THESPOOF_USE_STARTTLS", "true")
        monkeypatch.setenv("THESPOOF_SMTP_USERNAME", "testuser")

        config = SpoofConfig.from_env()
        assert config.smtp_host == "mail.test.com"
        assert config.smtp_port == 587
        assert config.use_starttls is True
        assert config.smtp_username == "testuser"

    def test_from_json_file(self):
        data = {
            "smtp_host": "json.test.com",
            "smtp_port": 465,
            "use_ssl": True,
        }
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as f:
            json.dump(data, f)
            f.flush()
            config = SpoofConfig.from_file(f.name)

        assert config.smtp_host == "json.test.com"
        assert config.smtp_port == 465
        assert config.use_ssl is True

    def test_from_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            SpoofConfig.from_file("/nonexistent/config.json")

    def test_from_file_unsupported_format(self):
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f:
            f.write(b"<config/>")
            f.flush()
            with pytest.raises(ValueError, match="Unsupported config format"):
                SpoofConfig.from_file(f.name)

    def test_to_dict_masks_password(self):
        config = SpoofConfig(smtp_password="secret123")
        d = config.to_dict()
        assert d["smtp_password"] == "***"

    def test_to_dict_no_password(self):
        config = SpoofConfig()
        d = config.to_dict()
        assert d["smtp_password"] == ""

    def test_summary(self):
        config = SpoofConfig(
            smtp_host="test.com",
            smtp_port=587,
            use_starttls=True,
            smtp_username="user",
        )
        summary = config.summary()
        assert "test.com:587" in summary
        assert "STARTTLS" in summary
        assert "user" in summary


# ─── Templates Tests ────────────────────────────────────────────────


class TestTemplates:
    """Tests for the educational email templates."""

    def test_list_templates(self):
        templates = list_templates()
        assert len(templates) >= 4
        keys = [t["key"] for t in templates]
        assert "basic" in keys
        assert "reply-to" in keys
        assert "internal" in keys
        assert "bcc" in keys

    def test_get_template(self):
        template = get_template("basic")
        assert "name" in template
        assert "email" in template
        assert "lesson" in template

    def test_get_template_invalid(self):
        with pytest.raises(ValueError, match="Unknown template"):
            get_template("nonexistent")

    def test_all_templates_build_valid_emails(self):
        """Every built-in template should produce a valid email."""
        for key, template in ALL_TEMPLATES.items():
            email = SpoofedEmail(**template["email"])
            msg = email.build_message()
            assert msg["From"] is not None, f"Template '{key}' missing From"
            assert msg["Subject"] is not None, f"Template '{key}' missing Subject"

    def test_all_templates_have_lessons(self):
        for key, template in ALL_TEMPLATES.items():
            assert "lesson" in template, f"Template '{key}' missing lesson"
            assert len(template["lesson"]) > 50, f"Template '{key}' lesson too short"
