"""
Example email templates for educational demonstrations.

These templates illustrate common spoofing scenarios that educators
can use to teach students about email security threats.

EDUCATIONAL PURPOSE ONLY.
"""

# Template: Basic spoofed email
BASIC_SPOOF = {
    "name": "Basic Spoof",
    "description": "Demonstrates a simple From header forgery.",
    "email": {
        "from_address": "ceo@example-company.com",
        "from_name": "John Smith, CEO",
        "to_addresses": ["employee@example-company.com"],
        "subject": "Urgent: Please Review",
        "body_text": (
            "Hi,\n\n"
            "Please review the attached document at your earliest convenience.\n\n"
            "Best regards,\n"
            "John Smith\n"
            "CEO, Example Company"
        ),
        "body_html": (
            "<html><body>"
            "<p>Hi,</p>"
            "<p>Please review the attached document at your earliest convenience.</p>"
            "<p>Best regards,<br>"
            "John Smith<br>"
            "<em>CEO, Example Company</em></p>"
            "</body></html>"
        ),
    },
    "lesson": (
        "This demonstrates how an attacker can forge the 'From' header to "
        "impersonate a CEO. In a real attack (Business Email Compromise/BEC), "
        "this might include a request for a wire transfer or sensitive data. "
        "Notice how the email appears to come from a legitimate address."
    ),
}

# Template: Reply-To mismatch
REPLY_TO_MISMATCH = {
    "name": "Reply-To Mismatch",
    "description": "Shows how Reply-To can redirect responses to the attacker.",
    "email": {
        "from_address": "support@trusted-bank.com",
        "from_name": "Trusted Bank Support",
        "to_addresses": ["customer@example.com"],
        "subject": "Account Verification Required",
        "reply_to": "attacker-inbox@evil-domain.com",
        "body_text": (
            "Dear Customer,\n\n"
            "We have detected unusual activity on your account. "
            "Please reply to this email with your account number "
            "to verify your identity.\n\n"
            "Sincerely,\n"
            "Trusted Bank Support Team"
        ),
    },
    "lesson": (
        "This shows how the Reply-To header can be set to a different address "
        "than the From header. When the victim replies, their response goes to "
        "the attacker's inbox, not to the displayed sender. Many email clients "
        "do not prominently display the Reply-To address, making this hard to "
        "detect without inspecting headers."
    ),
}

# Template: Internal phishing with custom headers
INTERNAL_PHISHING = {
    "name": "Internal Phishing with Custom Headers",
    "description": "Mimics an internal IT department email with forged headers.",
    "email": {
        "from_address": "it-security@your-organization.com",
        "from_name": "IT Security Team",
        "to_addresses": ["all-staff@your-organization.com"],
        "subject": "[ACTION REQUIRED] Password Expiration Notice",
        "priority": 1,
        "organization": "Your Organization IT Department",
        "x_mailer": "Microsoft Outlook 16.0",
        "body_text": (
            "IMPORTANT: Your password will expire in 24 hours.\n\n"
            "To avoid losing access, please update your password immediately "
            "by visiting our secure portal:\n\n"
            "https://password-reset.your-organization.com\n\n"
            "If you do not update your password, your account will be locked.\n\n"
            "IT Security Team\n"
            "Your Organization"
        ),
        "body_html": (
            "<html><body style='font-family: Calibri, sans-serif;'>"
            "<div style='background: #cc0000; color: white; padding: 10px; "
            "text-align: center; font-weight: bold;'>"
            "⚠️ IMPORTANT: Password Expiration Notice</div>"
            "<p>Your password will expire in <strong>24 hours</strong>.</p>"
            "<p>To avoid losing access, please update your password immediately:</p>"
            "<p style='text-align:center;'>"
            "<a href='https://password-reset.your-organization.com' "
            "style='background:#0078d4;color:white;padding:10px 20px;"
            "text-decoration:none;border-radius:4px;'>Reset Password Now</a></p>"
            "<p style='color:red;'>If you do not update your password, "
            "your account will be locked.</p>"
            "<hr><p style='font-size:11px;color:#666;'>"
            "IT Security Team | Your Organization</p>"
            "</body></html>"
        ),
        "custom_headers": {
            "X-Organization-ID": "ORG-12345",
            "X-Internal-Classification": "Confidential",
        },
    },
    "lesson": (
        "This template demonstrates a sophisticated internal phishing attack. "
        "Key observations:\n"
        "1. The From address uses an internal domain, appearing legitimate.\n"
        "2. Custom headers (X-Organization-ID) add false credibility.\n"
        "3. X-Mailer is forged to appear as Microsoft Outlook.\n"
        "4. High priority creates urgency, reducing critical thinking.\n"
        "5. The HTML version uses professional styling to appear official.\n"
        "6. The link could point to a credential-harvesting page.\n\n"
        "Defenses: SPF/DKIM/DMARC would flag this if sent from outside "
        "the organization. User training helps recognize urgency tactics."
    ),
}

# Template: BCC abuse for hidden recipients
BCC_DEMONSTRATION = {
    "name": "BCC Abuse Demonstration",
    "description": "Shows how BCC works and can be used to hide recipient lists.",
    "email": {
        "from_address": "newsletter@legitimate-service.com",
        "from_name": "Legitimate Service",
        "to_addresses": ["undisclosed-recipients@legitimate-service.com"],
        "bcc": [
            "victim1@example.com",
            "victim2@example.com",
            "victim3@example.com",
        ],
        "subject": "Important Account Update",
        "body_text": (
            "Dear Valued Customer,\n\n"
            "We are updating our terms of service. Please review the "
            "changes at the link below:\n\n"
            "https://legitimate-service.com/terms-update\n\n"
            "Thank you,\n"
            "Legitimate Service Team"
        ),
    },
    "lesson": (
        "This demonstrates BCC (Blind Carbon Copy) mechanics:\n"
        "1. BCC recipients receive the email but are not visible in headers.\n"
        "2. Each BCC recipient cannot see who else received the email.\n"
        "3. The To field shows 'undisclosed-recipients' - a common pattern.\n"
        "4. Attackers use BCC to mass-send phishing while hiding the scale.\n\n"
        "Educational value: Understanding BCC helps explain how mass phishing "
        "campaigns work and why recipients can't see other targets."
    ),
}

# All templates
ALL_TEMPLATES = {
    "basic": BASIC_SPOOF,
    "reply-to": REPLY_TO_MISMATCH,
    "internal": INTERNAL_PHISHING,
    "bcc": BCC_DEMONSTRATION,
}


def get_template(name: str) -> dict:
    """Get a template by name."""
    if name not in ALL_TEMPLATES:
        available = ", ".join(ALL_TEMPLATES.keys())
        raise ValueError(f"Unknown template '{name}'. Available: {available}")
    return ALL_TEMPLATES[name]


def list_templates() -> list[dict]:
    """List all available templates with descriptions."""
    return [
        {"key": key, "name": t["name"], "description": t["description"]}
        for key, t in ALL_TEMPLATES.items()
    ]
