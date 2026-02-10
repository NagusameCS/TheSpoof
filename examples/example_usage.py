"""
Example: Using TheSpoof programmatically in a Python script.

This example demonstrates how to use TheSpoof as a library for
building educational demonstrations or integration into security
training platforms.

EDUCATIONAL PURPOSE ONLY.
"""

from thespoof import SpoofedEmail, SpoofConfig, send_spoofed_email


def example_basic_send():
    """
    Example 1: Send a basic spoofed email.

    This demonstrates the minimum required fields to construct
    and send a spoofed email.
    """
    # Configure SMTP connection
    config = SpoofConfig(
        smtp_host="localhost",
        smtp_port=25,
    )

    # Build the spoofed email
    email = SpoofedEmail(
        from_address="ceo@example.com",
        from_name="John Smith, CEO",
        to_addresses=["target@example.com"],
        subject="Important: Please Review",
        body_text="Please review the attached quarterly report.\n\nBest regards,\nJohn Smith",
    )

    # Preview without sending (dry run)
    result = send_spoofed_email(email, config, dry_run=True)
    print(result["preview"])


def example_full_featured():
    """
    Example 2: Full-featured spoofed email with all fields.

    This demonstrates every available option including HTML body,
    CC/BCC, custom headers, and attachments.
    """
    config = SpoofConfig(
        smtp_host="smtp.example.com",
        smtp_port=587,
        smtp_username="user@example.com",
        smtp_password="password",
        use_starttls=True,
    )

    email = SpoofedEmail(
        # Sender
        from_address="it-department@company.com",
        from_name="IT Security Team",

        # Recipients
        to_addresses=["employee@company.com"],
        cc=["manager@company.com"],
        bcc=["security-audit@company.com"],

        # Content
        subject="[IT Security] Password Policy Update",
        body_text=(
            "Dear Employee,\n\n"
            "Our password policy has been updated. "
            "Please review the new requirements.\n\n"
            "IT Security Team"
        ),
        body_html=(
            "<html><body>"
            "<h2>Password Policy Update</h2>"
            "<p>Dear Employee,</p>"
            "<p>Our password policy has been updated. "
            "Please review the new requirements.</p>"
            "<p>IT Security Team</p>"
            "</body></html>"
        ),

        # Additional headers
        reply_to="helpdesk@company.com",
        return_path="bounce@company.com",
        priority=1,  # High priority
        organization="Company Inc.",
        x_mailer="Microsoft Outlook 16.0",

        # Custom headers
        custom_headers={
            "X-Internal-ID": "SEC-2026-001",
            "List-Unsubscribe": "<mailto:unsubscribe@company.com>",
        },
    )

    # Preview
    print(email.preview())
    print(config.summary())

    # Dry run
    result = send_spoofed_email(email, config, dry_run=True)
    print(f"\nResult: {result['message']}")


def example_environment_config():
    """
    Example 3: Load configuration from environment variables.

    Set these environment variables before running:
        export THESPOOF_SMTP_HOST=smtp.example.com
        export THESPOOF_SMTP_PORT=587
        export THESPOOF_SMTP_USERNAME=user@example.com
        export THESPOOF_SMTP_PASSWORD=secret
        export THESPOOF_USE_STARTTLS=true
    """
    config = SpoofConfig.from_env()
    print(config.summary())


def example_template_based():
    """
    Example 4: Use built-in educational templates.
    """
    from thespoof.templates import ALL_TEMPLATES, list_templates

    # List available templates
    print("Available Educational Templates:")
    for tmpl in list_templates():
        print(f"  - {tmpl['key']}: {tmpl['name']} - {tmpl['description']}")

    # Use a template
    template = ALL_TEMPLATES["basic"]
    email = SpoofedEmail(**template["email"])
    print(f"\n--- Template: {template['name']} ---")
    print(email.preview())
    print(f"\n📚 Lesson: {template['lesson']}")


if __name__ == "__main__":
    print("=" * 60)
    print("  TheSpoof - Educational Examples")
    print("  ⚠️  FOR EDUCATIONAL USE ONLY ⚠️")
    print("=" * 60)

    print("\n\n--- Example 1: Basic Send (Dry Run) ---\n")
    example_basic_send()

    print("\n\n--- Example 2: Full Featured (Dry Run) ---\n")
    example_full_featured()

    print("\n\n--- Example 4: Template Based ---\n")
    example_template_based()
