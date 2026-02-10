# TheSpoof

**Educational Email Spoofing Tool for Cybersecurity Training**

> **WARNING: This tool is for EDUCATIONAL and AUTHORIZED use only.** Unauthorized use to impersonate, defraud, or send unsolicited emails is illegal. See [DISCLAIMER.md](DISCLAIMER.md) for full terms.

---

## What is TheSpoof?

TheSpoof is an open-source educational tool that demonstrates how email spoofing works. It gives educators, students, and security professionals hands-on experience with email header manipulation to understand why modern email authentication (SPF, DKIM, DMARC) is critical.

### Why does this exist?

Email spoofing is behind **90%+ of cyberattacks** that start with phishing. Understanding the attack is the first step to building the defense. TheSpoof provides:

- **Transparent mechanics** - See exactly how every email header can be crafted
- **Hands-on learning** - More effective than slides or lectures alone
- **Realistic training** - Build security awareness programs with practical demonstrations
- **Defense insight** - Understand what SPF, DKIM, and DMARC protect against

---

## Features

| Feature | Description |
|---|---|
| **Full Header Control** | From, To, CC, BCC, Reply-To, Return-Path, custom headers |
| **HTML & Plain Text** | Multipart emails with both plain-text and HTML bodies |
| **Attachments** | Attach files to demonstrate payload delivery vectors |
| **Priority & Metadata** | X-Priority, Organization, X-Mailer headers |
| **Interactive Mode** | Step-by-step guided email builder for workshops |
| **CLI Mode** | Full command-line interface for scripting and automation |
| **Dry Run** | Preview emails without sending (safe for demonstrations) |
| **JSON Templates** | Save and share email templates for consistent training |
| **Config Management** | JSON/YAML config files + environment variables for SMTP |
| **Educational Templates** | Built-in scenario templates with lesson explanations |
| **Python Library** | Use programmatically in your own training platforms |

---

## Installation

### Requirements

- Python 3.10+
- Access to an SMTP server (for sending; dry-run mode needs no server)

### Install from source

```bash
git clone https://github.com/NagusameCS/TheSpoof.git
cd TheSpoof
pip install -e .
```

### Install with YAML config support

```bash
pip install -e ".[yaml]"
```

### Install with development tools

```bash
pip install -e ".[dev]"
```

---

## Quick Start

### 1. Dry Run (No SMTP server needed)

Preview a spoofed email without sending:

```bash
thespoof send \
  --from "ceo@example.com" \
  --from-name "John Smith, CEO" \
  --to target@example.com \
  --subject "Urgent: Wire Transfer Needed" \
  --body "Please process the attached wire transfer immediately." \
  --dry-run \
  --no-confirm
```

### 2. Interactive Mode

Guided step-by-step email builder (great for workshops):

```bash
thespoof interactive
```

### 3. Full Example with SMTP

```bash
thespoof send \
  --from "it-security@company.com" \
  --from-name "IT Security Team" \
  --to employee@company.com \
  --cc manager@company.com \
  --bcc audit@company.com \
  --subject "[ACTION REQUIRED] Password Expiration" \
  --body "Your password expires in 24 hours. Click here to reset." \
  --html "<p>Your password expires in <b>24 hours</b>. <a href='#'>Reset now</a>.</p>" \
  --reply-to helpdesk@company.com \
  --priority 1 \
  --organization "Company Inc." \
  --x-mailer "Microsoft Outlook 16.0" \
  --header X-Internal-ID SEC-2026-001 \
  --smtp-host smtp.example.com \
  --smtp-port 587 \
  --starttls \
  --smtp-user user@example.com \
  --smtp-pass "password"
```

### 4. Using JSON Templates

Preview from a template file:

```bash
thespoof preview examples/email_template.json
```

### 5. Generate Sample Config

```bash
thespoof config --format json --output my-config.json
thespoof config --format yaml --output my-config.yaml
```

Then use the config file:

```bash
thespoof send --config my-config.json --from "..." --to "..." --subject "..." --body "..."
```

---

## Python Library Usage

Use TheSpoof programmatically in your own security training platforms:

```python
from thespoof import SpoofedEmail, SpoofConfig, send_spoofed_email

# Configure SMTP
config = SpoofConfig(
    smtp_host="smtp.example.com",
    smtp_port=587,
    use_starttls=True,
    smtp_username="user@example.com",
    smtp_password="password",
)

# Build a spoofed email
email = SpoofedEmail(
    from_address="ceo@company.com",
    from_name="Jane Doe, CEO",
    to_addresses=["employee@company.com"],
    cc=["manager@company.com"],
    bcc=["security-team@company.com"],
    subject="Q4 Review - Please Read",
    body_text="Please review the attached report before Friday.",
    body_html="<p>Please review the attached report before <b>Friday</b>.</p>",
    reply_to="jane@company.com",
    priority=1,
    organization="Company Inc.",
    x_mailer="Microsoft Outlook 16.0",
    custom_headers={"X-Campaign-ID": "training-2026"},
)

# Preview without sending
print(email.preview())

# Dry run (builds message but doesn't send)
result = send_spoofed_email(email, config, dry_run=True)
print(result["raw_message"])

# Actually send (requires working SMTP)
# result = send_spoofed_email(email, config)
```

### Built-in Educational Templates

```python
from thespoof.templates import ALL_TEMPLATES, list_templates

# List available templates
for t in list_templates():
    print(f"{t['key']}: {t['name']} - {t['description']}")

# Use a template
template = ALL_TEMPLATES["internal"]
email = SpoofedEmail(**template["email"])
print(email.preview())
print(f"Lesson: {template['lesson']}")
```

Available templates:
- **basic** - Simple From header forgery (Business Email Compromise)
- **reply-to** - Reply-To mismatch attack (credential harvesting)
- **internal** - Internal phishing with custom headers (IT impersonation)
- **bcc** - BCC abuse for mass phishing demonstration

---

## Configuration

### Environment Variables

```bash
export THESPOOF_SMTP_HOST=smtp.example.com
export THESPOOF_SMTP_PORT=587
export THESPOOF_SMTP_USERNAME=user@example.com
export THESPOOF_SMTP_PASSWORD=secret
export THESPOOF_USE_STARTTLS=true
export THESPOOF_VERBOSE=true
```

### Config File (JSON)

```json
{
    "smtp_host": "smtp.example.com",
    "smtp_port": 587,
    "smtp_username": "user@example.com",
    "smtp_password": "app-password",
    "use_starttls": true
}
```

### Config File (YAML)

```yaml
smtp_host: "smtp.example.com"
smtp_port: 587
smtp_username: "user@example.com"
smtp_password: "app-password"
use_starttls: true
```

### Priority Order

1. CLI arguments (highest)
2. Config file (`--config`)
3. Environment variables
4. Default values (lowest)

---

## Email Fields Reference

| Field | CLI Flag | Description |
|---|---|---|
| From Address | `--from` / `-f` | Spoofed sender email address |
| From Name | `--from-name` | Spoofed sender display name |
| To | `--to` / `-t` | Recipient address(es) |
| CC | `--cc` | Carbon copy recipients |
| BCC | `--bcc` | Blind carbon copy recipients (hidden) |
| Subject | `--subject` / `-s` | Email subject line |
| Body (text) | `--body` / `-b` | Plain-text body |
| Body (file) | `--body-file` | Read body from file |
| HTML Body | `--html` | HTML body content |
| HTML (file) | `--html-file` | Read HTML body from file |
| Reply-To | `--reply-to` | Where replies are directed |
| Return-Path | `--return-path` | Envelope sender / bounce address |
| Priority | `--priority` | 1=High, 3=Normal, 5=Low |
| Organization | `--organization` | Organization header |
| X-Mailer | `--x-mailer` | Mail client identifier |
| Custom Header | `--header NAME VAL` | Any additional header |
| Attachment | `--attachment` | File(s) to attach |
| Message-ID | `--message-id` | Custom Message-ID |

---

## Educational Background

### How Email Spoofing Works

Email was designed in a time when the internet was a trusted network. The SMTP protocol (RFC 5321) has **no built-in sender verification**. When an email is sent:

1. The sending server connects to the receiving server
2. It declares `MAIL FROM: <sender>` (the envelope sender)
3. It declares `RCPT TO: <recipient>`
4. It sends the message `DATA`, which includes headers like `From: ...`

**The crucial vulnerability**: Steps 2 and 4 are independent. The `MAIL FROM` in step 2 doesn't have to match the `From:` header in step 4. Neither is verified against the actual sender.

### Defenses

| Defense | What It Does | Limitation |
|---|---|---|
| **SPF** | Verifies the sending server is authorized for the domain | Only checks envelope sender, not header From |
| **DKIM** | Cryptographically signs the message | Doesn't prevent display-name spoofing |
| **DMARC** | Aligns SPF/DKIM with the From header | Requires proper deployment by both sender & receiver |
| **User Training** | Teaches users to recognize suspicious emails | Human error remains a factor |

### Recommended Teaching Flow

1. **Demonstrate** - Use TheSpoof to show how easy spoofing is
2. **Inspect** - Examine the raw email headers together
3. **Detect** - Show how SPF/DKIM/DMARC flags the forgery
4. **Defend** - Configure email authentication on a test domain
5. **Practice** - Run a controlled phishing exercise

---

## Project Structure

```
TheSpoof/
├── thespoof/
│   ├── __init__.py          # Package init, version, exports
│   ├── spoofer.py           # Core: SpoofedEmail class & send function
│   ├── cli.py               # CLI: argparse interface & interactive mode
│   ├── config.py            # Config: SMTP settings management
│   └── templates.py         # Educational email templates with lessons
├── examples/
│   ├── example_usage.py     # Python library usage examples
│   └── email_template.json  # Sample JSON email template
├── tests/
│   └── test_spoofer.py      # Unit tests
├── pyproject.toml            # Package config & dependencies
├── config.example.json       # Sample SMTP config (JSON)
├── config.example.yaml       # Sample SMTP config (YAML)
├── DISCLAIMER.md             # Legal & ethical usage terms
├── LICENSE                   # MIT License
├── README.md                 # This file
└── .gitignore
```

---

## License

MIT License - See [LICENSE](LICENSE) for details.

---

## Disclaimer

**TheSpoof is an EDUCATIONAL tool.** It exists to help cybersecurity educators teach about email security vulnerabilities in a transparent, hands-on way.

**Unauthorized use to impersonate others, commit fraud, or send unsolicited emails is illegal and unethical.**

By using this tool, you confirm you have proper authorization for all activities. See [DISCLAIMER.md](DISCLAIMER.md) for complete terms.

---

*Built for educators, by the security community.*