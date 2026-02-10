"""
TheSpoof - Educational Email Spoofing Tool
===========================================

⚠️  EDUCATIONAL PURPOSE ONLY ⚠️

TheSpoof is an educational tool designed to teach educators, students, and IT
professionals about email security vulnerabilities, specifically how email
spoofing works. Understanding these techniques is critical for building
effective defenses against phishing and social engineering attacks.

This tool is intended for use in:
  - Cybersecurity courses and workshops
  - Security awareness training programs
  - Penetration testing (with explicit written authorization)
  - Research into email authentication mechanisms (SPF, DKIM, DMARC)

UNAUTHORIZED USE OF THIS TOOL TO IMPERSONATE OTHERS, COMMIT FRAUD, OR SEND
UNSOLICITED EMAILS IS ILLEGAL AND UNETHICAL. Users are solely responsible
for ensuring compliance with all applicable laws and regulations.

Licensed under the MIT License.
"""

__version__ = "1.0.0"
__author__ = "TheSpoof Contributors"
__license__ = "MIT"

from thespoof.spoofer import SpoofedEmail, send_spoofed_email
from thespoof.config import SpoofConfig

__all__ = ["SpoofedEmail", "send_spoofed_email", "SpoofConfig"]
