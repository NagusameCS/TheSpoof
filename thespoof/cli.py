"""
CLI interface for TheSpoof - Educational Email Spoofing Tool.

Provides both an interactive guided mode and a full command-line argument
mode for constructing and sending spoofed emails.

EDUCATIONAL PURPOSE ONLY.
"""

import argparse
import sys
import os
import json
from pathlib import Path

from thespoof import __version__
from thespoof.spoofer import SpoofedEmail, send_spoofed_email
from thespoof.config import SpoofConfig


BANNER = r"""
 _____ _          ____                    __
|_   _| |__   ___/ ___| _ __   ___   ___ / _|
  | | | '_ \ / _ \___ \| '_ \ / _ \ / _ \ |_
  | | | | | |  __/___) | |_) | (_) | (_) |  _|
  |_| |_| |_|\___|____/| .__/ \___/ \___/|_|
                        |_|
  Educational Email Spoofing Tool v{version}
  ⚠️  FOR EDUCATIONAL & AUTHORIZED USE ONLY ⚠️
"""

DISCLAIMER = """
┌─────────────────────────────────────────────────────────────────┐
│                        ⚠️  DISCLAIMER ⚠️                        │
│                                                                 │
│  TheSpoof is an EDUCATIONAL tool for teaching about email       │
│  security vulnerabilities. It is designed for:                  │
│                                                                 │
│    • Cybersecurity courses and workshops                        │
│    • Security awareness training                                │
│    • Authorized penetration testing                             │
│    • Email authentication research (SPF/DKIM/DMARC)            │
│                                                                 │
│  Unauthorized use to impersonate, defraud, or send unsolicited  │
│  emails is ILLEGAL. You are solely responsible for ensuring     │
│  compliance with all applicable laws.                           │
│                                                                 │
│  By using this tool, you confirm you have proper authorization. │
└─────────────────────────────────────────────────────────────────┘
"""


def print_banner():
    """Print the application banner."""
    print(BANNER.format(version=__version__))


def print_disclaimer():
    """Print the legal disclaimer."""
    print(DISCLAIMER)


def get_confirmation() -> bool:
    """Ask user to confirm they accept the educational use terms."""
    response = input(
        "\nDo you confirm this is for EDUCATIONAL/AUTHORIZED use only? [y/N]: "
    ).strip().lower()
    return response in ("y", "yes")


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser with all CLI options."""
    parser = argparse.ArgumentParser(
        prog="thespoof",
        description="TheSpoof - Educational Email Spoofing Tool",
        epilog="⚠️  FOR EDUCATIONAL & AUTHORIZED USE ONLY. See README for details.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"TheSpoof v{__version__}",
    )

    # --- Subcommands ---
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- SEND subcommand ---
    send_parser = subparsers.add_parser(
        "send",
        help="Send a spoofed email",
        description="Construct and send a spoofed email with custom headers.",
    )

    # Sender
    send_parser.add_argument(
        "--from", "-f",
        dest="from_address",
        required=True,
        help="Spoofed sender email address",
    )
    send_parser.add_argument(
        "--from-name",
        dest="from_name",
        default="",
        help="Spoofed sender display name",
    )

    # Recipients
    send_parser.add_argument(
        "--to", "-t",
        dest="to_addresses",
        required=True,
        nargs="+",
        help="Recipient email address(es)",
    )
    send_parser.add_argument(
        "--cc",
        nargs="+",
        default=[],
        help="CC recipient email address(es)",
    )
    send_parser.add_argument(
        "--bcc",
        nargs="+",
        default=[],
        help="BCC recipient email address(es)",
    )

    # Content
    send_parser.add_argument(
        "--subject", "-s",
        required=True,
        help="Email subject line",
    )
    send_parser.add_argument(
        "--body", "-b",
        dest="body_text",
        help="Plain-text email body (or use --body-file)",
    )
    send_parser.add_argument(
        "--body-file",
        dest="body_file",
        help="Path to file containing the plain-text body",
    )
    send_parser.add_argument(
        "--html",
        dest="body_html",
        default="",
        help="HTML email body (or use --html-file)",
    )
    send_parser.add_argument(
        "--html-file",
        dest="html_file",
        help="Path to file containing the HTML body",
    )

    # Additional headers
    send_parser.add_argument(
        "--reply-to",
        dest="reply_to",
        default="",
        help="Reply-To address",
    )
    send_parser.add_argument(
        "--return-path",
        dest="return_path",
        default="",
        help="Return-Path / envelope sender",
    )
    send_parser.add_argument(
        "--priority",
        type=int,
        choices=[1, 3, 5],
        default=None,
        help="Email priority: 1=High, 3=Normal, 5=Low",
    )
    send_parser.add_argument(
        "--organization",
        default="",
        help="Organization header",
    )
    send_parser.add_argument(
        "--x-mailer",
        dest="x_mailer",
        default="",
        help="X-Mailer header",
    )
    send_parser.add_argument(
        "--header",
        dest="headers",
        nargs=2,
        action="append",
        metavar=("NAME", "VALUE"),
        default=[],
        help="Custom header (can be repeated): --header X-Custom value",
    )
    send_parser.add_argument(
        "--attachment",
        dest="attachments",
        nargs="+",
        default=[],
        help="File path(s) to attach",
    )
    send_parser.add_argument(
        "--message-id",
        dest="message_id",
        default="",
        help="Custom Message-ID header",
    )

    # SMTP configuration
    send_parser.add_argument(
        "--smtp-host",
        dest="smtp_host",
        help="SMTP server hostname (default: localhost)",
    )
    send_parser.add_argument(
        "--smtp-port",
        dest="smtp_port",
        type=int,
        help="SMTP server port (default: 25)",
    )
    send_parser.add_argument(
        "--smtp-user",
        dest="smtp_username",
        help="SMTP username for authentication",
    )
    send_parser.add_argument(
        "--smtp-pass",
        dest="smtp_password",
        help="SMTP password for authentication",
    )
    send_parser.add_argument(
        "--ssl",
        dest="use_ssl",
        action="store_true",
        help="Use implicit SSL/TLS (port 465)",
    )
    send_parser.add_argument(
        "--starttls",
        dest="use_starttls",
        action="store_true",
        help="Use STARTTLS (port 587)",
    )
    send_parser.add_argument(
        "--skip-ssl-verify",
        dest="skip_ssl_verify",
        action="store_true",
        help="Skip SSL certificate verification (insecure)",
    )
    send_parser.add_argument(
        "--timeout",
        type=int,
        help="SMTP connection timeout in seconds",
    )
    send_parser.add_argument(
        "--config",
        dest="config_file",
        help="Path to config file (JSON or YAML)",
    )

    # Behavior
    send_parser.add_argument(
        "--dry-run",
        dest="dry_run",
        action="store_true",
        help="Preview email without sending",
    )
    send_parser.add_argument(
        "--no-confirm",
        dest="no_confirm",
        action="store_true",
        help="Skip the confirmation prompt",
    )
    send_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output",
    )
    send_parser.add_argument(
        "--json-output",
        dest="json_output",
        action="store_true",
        help="Output results as JSON",
    )

    # --- INTERACTIVE subcommand ---
    interactive_parser = subparsers.add_parser(
        "interactive",
        help="Launch interactive guided mode",
        description="Step-by-step guided email construction wizard.",
    )
    interactive_parser.add_argument(
        "--config",
        dest="config_file",
        help="Path to config file (JSON or YAML)",
    )

    # --- PREVIEW subcommand ---
    preview_parser = subparsers.add_parser(
        "preview",
        help="Preview an email from a JSON template",
        description="Load and preview an email from a JSON template file.",
    )
    preview_parser.add_argument(
        "template",
        help="Path to JSON email template file",
    )

    # --- CONFIG subcommand ---
    config_parser = subparsers.add_parser(
        "config",
        help="Generate a sample configuration file",
        description="Generate a sample SMTP configuration file.",
    )
    config_parser.add_argument(
        "--format",
        choices=["json", "yaml"],
        default="json",
        help="Configuration file format (default: json)",
    )
    config_parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path (default: stdout)",
    )

    return parser


def interactive_mode(config: SpoofConfig):
    """Run the interactive guided email construction wizard."""
    print_banner()
    print_disclaimer()

    if not get_confirmation():
        print("\nExiting. Confirmation required to proceed.")
        sys.exit(0)

    print("\n--- Interactive Email Builder ---\n")

    # From
    from_address = input("Spoofed From address: ").strip()
    from_name = input("Spoofed From name (optional, press Enter to skip): ").strip()

    # To
    to_input = input("To address(es) (comma-separated): ").strip()
    to_addresses = [addr.strip() for addr in to_input.split(",") if addr.strip()]

    # CC
    cc_input = input("CC address(es) (comma-separated, Enter to skip): ").strip()
    cc = [addr.strip() for addr in cc_input.split(",") if addr.strip()] if cc_input else []

    # BCC
    bcc_input = input("BCC address(es) (comma-separated, Enter to skip): ").strip()
    bcc = [addr.strip() for addr in bcc_input.split(",") if addr.strip()] if bcc_input else []

    # Subject
    subject = input("Subject: ").strip()

    # Body
    print("Body (plain text). Enter your message, then type 'END' on a new line:")
    body_lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        body_lines.append(line)
    body_text = "\n".join(body_lines)

    # HTML body
    html_choice = input("Include HTML body? [y/N]: ").strip().lower()
    body_html = ""
    if html_choice in ("y", "yes"):
        print("HTML body. Enter your HTML, then type 'END' on a new line:")
        html_lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            html_lines.append(line)
        body_html = "\n".join(html_lines)

    # Reply-To
    reply_to = input("Reply-To address (Enter to skip): ").strip()

    # Priority
    priority_input = input("Priority [1=High, 3=Normal, 5=Low] (Enter to skip): ").strip()
    priority = int(priority_input) if priority_input in ("1", "3", "5") else None

    # Build email
    email = SpoofedEmail(
        from_address=from_address,
        from_name=from_name,
        to_addresses=to_addresses,
        cc=cc,
        bcc=bcc,
        subject=subject,
        body_text=body_text,
        body_html=body_html,
        reply_to=reply_to,
        priority=priority,
    )

    # Preview
    print("\n" + email.preview())

    # SMTP config summary
    print("\n" + config.summary())

    # Confirm send
    action = input("\n[S]end, [D]ry Run, or [C]ancel? ").strip().lower()
    if action in ("s", "send"):
        result = send_spoofed_email(email, config)
    elif action in ("d", "dry", "dry run"):
        result = send_spoofed_email(email, config, dry_run=True)
    else:
        print("Cancelled.")
        return

    if result["success"]:
        print(f"\n✅ {result['message']}")
    else:
        print(f"\n❌ {result['message']}")

    if "raw_message" in result:
        show_raw = input("\nShow raw message? [y/N]: ").strip().lower()
        if show_raw in ("y", "yes"):
            print("\n--- Raw Email Message ---")
            print(result["raw_message"])


def handle_send(args, config: SpoofConfig):
    """Handle the 'send' subcommand."""
    # Resolve body text
    body_text = args.body_text or ""
    if args.body_file:
        body_text = Path(args.body_file).read_text()
    if not body_text:
        print("Error: Provide --body or --body-file for the email body.", file=sys.stderr)
        sys.exit(1)

    # Resolve HTML body
    body_html = args.body_html or ""
    if args.html_file:
        body_html = Path(args.html_file).read_text()

    # Custom headers
    custom_headers = {}
    for name, value in args.headers:
        custom_headers[name] = value

    # Build email
    email = SpoofedEmail(
        from_address=args.from_address,
        from_name=args.from_name,
        to_addresses=args.to_addresses,
        cc=args.cc,
        bcc=args.bcc,
        subject=args.subject,
        body_text=body_text,
        body_html=body_html,
        reply_to=args.reply_to,
        return_path=args.return_path,
        priority=args.priority,
        organization=args.organization,
        x_mailer=args.x_mailer,
        custom_headers=custom_headers,
        attachments=args.attachments,
        message_id=args.message_id,
    )

    # Show preview / confirmation
    if not args.no_confirm and not args.dry_run:
        print_banner()
        print_disclaimer()
        print(email.preview())
        print(config.summary())
        if not get_confirmation():
            print("Aborted.")
            sys.exit(0)

    if args.verbose:
        print(email.preview())
        print(config.summary())

    # Send
    result = send_spoofed_email(email, config, dry_run=args.dry_run)

    # Output
    if args.json_output:
        # Don't include raw_message in JSON to keep it clean
        output = {"success": result["success"], "message": result["message"]}
        print(json.dumps(output, indent=2))
    else:
        if result["success"]:
            print(f"✅ {result['message']}")
        else:
            print(f"❌ {result['message']}", file=sys.stderr)

        if "raw_message" in result and args.verbose:
            print("\n--- Raw Email Message ---")
            print(result["raw_message"])

    sys.exit(0 if result["success"] else 1)


def handle_preview(args):
    """Handle the 'preview' subcommand."""
    template_path = Path(args.template)
    if not template_path.exists():
        print(f"Error: Template file not found: {args.template}", file=sys.stderr)
        sys.exit(1)

    with open(template_path) as f:
        data = json.load(f)

    email = SpoofedEmail(
        from_address=data.get("from_address", ""),
        from_name=data.get("from_name", ""),
        to_addresses=data.get("to_addresses", []),
        cc=data.get("cc", []),
        bcc=data.get("bcc", []),
        subject=data.get("subject", ""),
        body_text=data.get("body_text", ""),
        body_html=data.get("body_html", ""),
        reply_to=data.get("reply_to", ""),
        return_path=data.get("return_path", ""),
        priority=data.get("priority"),
        organization=data.get("organization", ""),
        x_mailer=data.get("x_mailer", ""),
        custom_headers=data.get("custom_headers", {}),
        attachments=data.get("attachments", []),
        message_id=data.get("message_id", ""),
    )

    print(email.preview())


def handle_config(args):
    """Handle the 'config' subcommand - generate sample config."""
    sample = {
        "smtp_host": "smtp.example.com",
        "smtp_port": 587,
        "smtp_username": "your-username",
        "smtp_password": "your-password",
        "use_ssl": False,
        "use_starttls": True,
        "skip_ssl_verify": False,
        "timeout": 30,
        "verbose": False,
    }

    if args.format == "json":
        content = json.dumps(sample, indent=2) + "\n"
    else:
        # Simple YAML output without requiring PyYAML
        lines = []
        for key, value in sample.items():
            if isinstance(value, bool):
                lines.append(f"{key}: {'true' if value else 'false'}")
            elif isinstance(value, str):
                lines.append(f'{key}: "{value}"')
            else:
                lines.append(f"{key}: {value}")
        content = "\n".join(lines) + "\n"

    if args.output:
        Path(args.output).write_text(content)
        print(f"Sample config written to: {args.output}")
    else:
        print(content)


def resolve_config(args) -> SpoofConfig:
    """
    Resolve SMTP configuration from multiple sources.

    Priority: CLI args > config file > environment variables > defaults.
    """
    # Start from environment or defaults
    if hasattr(args, "config_file") and args.config_file:
        config = SpoofConfig.from_file(args.config_file)
    else:
        config = SpoofConfig.from_env()

    # Override with CLI arguments if provided
    if hasattr(args, "smtp_host") and args.smtp_host:
        config.smtp_host = args.smtp_host
    if hasattr(args, "smtp_port") and args.smtp_port:
        config.smtp_port = args.smtp_port
    if hasattr(args, "smtp_username") and args.smtp_username:
        config.smtp_username = args.smtp_username
    if hasattr(args, "smtp_password") and args.smtp_password:
        config.smtp_password = args.smtp_password
    if hasattr(args, "use_ssl") and args.use_ssl:
        config.use_ssl = True
    if hasattr(args, "use_starttls") and args.use_starttls:
        config.use_starttls = True
    if hasattr(args, "skip_ssl_verify") and args.skip_ssl_verify:
        config.skip_ssl_verify = True
    if hasattr(args, "timeout") and args.timeout is not None:
        config.timeout = args.timeout
    if hasattr(args, "verbose") and args.verbose:
        config.verbose = True

    return config


def main():
    """Main entry point for the CLI."""
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        print_banner()
        parser.print_help()
        sys.exit(0)

    if args.command == "config":
        handle_config(args)
    elif args.command == "preview":
        handle_preview(args)
    elif args.command == "interactive":
        config = resolve_config(args)
        interactive_mode(config)
    elif args.command == "send":
        config = resolve_config(args)
        handle_send(args, config)


if __name__ == "__main__":
    main()
