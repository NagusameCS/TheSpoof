"""
Configuration handling for TheSpoof.

Manages SMTP server settings and tool configuration, supporting
environment variables, config files (YAML/JSON), and CLI overrides.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path


@dataclass
class SpoofConfig:
    """
    SMTP and application configuration.

    Configuration priority (highest to lowest):
    1. Explicit arguments passed to constructor
    2. Environment variables
    3. Config file values
    4. Default values

    Attributes:
        smtp_host: SMTP server hostname or IP.
        smtp_port: SMTP server port.
        smtp_username: SMTP authentication username.
        smtp_password: SMTP authentication password.
        use_ssl: Use implicit TLS/SSL (typically port 465).
        use_starttls: Use STARTTLS upgrade (typically port 587).
        skip_ssl_verify: Skip SSL certificate verification (insecure).
        timeout: Connection timeout in seconds.
        verbose: Enable verbose output / debug logging.
    """

    smtp_host: str = "localhost"
    smtp_port: int = 25
    smtp_username: str = ""
    smtp_password: str = ""
    use_ssl: bool = False
    use_starttls: bool = False
    skip_ssl_verify: bool = False
    timeout: int = 30
    verbose: bool = False

    @classmethod
    def from_env(cls) -> "SpoofConfig":
        """
        Create configuration from environment variables.

        Supported environment variables:
            THESPOOF_SMTP_HOST, THESPOOF_SMTP_PORT,
            THESPOOF_SMTP_USERNAME, THESPOOF_SMTP_PASSWORD,
            THESPOOF_USE_SSL, THESPOOF_USE_STARTTLS,
            THESPOOF_SKIP_SSL_VERIFY, THESPOOF_TIMEOUT,
            THESPOOF_VERBOSE
        """
        def _bool(val: str) -> bool:
            return val.lower() in ("1", "true", "yes", "on")

        return cls(
            smtp_host=os.environ.get("THESPOOF_SMTP_HOST", "localhost"),
            smtp_port=int(os.environ.get("THESPOOF_SMTP_PORT", "25")),
            smtp_username=os.environ.get("THESPOOF_SMTP_USERNAME", ""),
            smtp_password=os.environ.get("THESPOOF_SMTP_PASSWORD", ""),
            use_ssl=_bool(os.environ.get("THESPOOF_USE_SSL", "false")),
            use_starttls=_bool(os.environ.get("THESPOOF_USE_STARTTLS", "false")),
            skip_ssl_verify=_bool(os.environ.get("THESPOOF_SKIP_SSL_VERIFY", "false")),
            timeout=int(os.environ.get("THESPOOF_TIMEOUT", "30")),
            verbose=_bool(os.environ.get("THESPOOF_VERBOSE", "false")),
        )

    @classmethod
    def from_file(cls, path: str) -> "SpoofConfig":
        """
        Load configuration from a JSON or YAML file.

        Args:
            path: Path to the configuration file.

        Returns:
            SpoofConfig: Parsed configuration.
        """
        filepath = Path(path)
        if not filepath.exists():
            raise FileNotFoundError(f"Config file not found: {path}")

        with open(filepath) as f:
            if filepath.suffix in (".yaml", ".yml"):
                try:
                    import yaml
                    data = yaml.safe_load(f)
                except ImportError:
                    raise ImportError(
                        "PyYAML is required for YAML config files. "
                        "Install it with: pip install pyyaml"
                    )
            elif filepath.suffix == ".json":
                data = json.load(f)
            else:
                raise ValueError(
                    f"Unsupported config format: {filepath.suffix} "
                    "(use .json, .yaml, or .yml)"
                )

        if not isinstance(data, dict):
            raise ValueError("Config file must contain a JSON/YAML object at root level.")

        # Map config keys to dataclass fields
        field_map = {
            "smtp_host": str,
            "smtp_port": int,
            "smtp_username": str,
            "smtp_password": str,
            "use_ssl": bool,
            "use_starttls": bool,
            "skip_ssl_verify": bool,
            "timeout": int,
            "verbose": bool,
        }

        kwargs = {}
        for key, cast in field_map.items():
            if key in data:
                kwargs[key] = cast(data[key])

        return cls(**kwargs)

    def to_dict(self) -> dict:
        """Export configuration as a dictionary (passwords masked)."""
        return {
            "smtp_host": self.smtp_host,
            "smtp_port": self.smtp_port,
            "smtp_username": self.smtp_username,
            "smtp_password": "***" if self.smtp_password else "",
            "use_ssl": self.use_ssl,
            "use_starttls": self.use_starttls,
            "skip_ssl_verify": self.skip_ssl_verify,
            "timeout": self.timeout,
            "verbose": self.verbose,
        }

    def summary(self) -> str:
        """Return a human-readable summary of the configuration."""
        lines = [
            "SMTP Configuration:",
            f"  Host:       {self.smtp_host}:{self.smtp_port}",
            f"  Auth:       {'Yes (' + self.smtp_username + ')' if self.smtp_username else 'None'}",
            f"  SSL/TLS:    {'Implicit SSL' if self.use_ssl else 'STARTTLS' if self.use_starttls else 'None (plaintext)'}",
            f"  SSL Verify: {'Disabled ⚠️' if self.skip_ssl_verify else 'Enabled'}",
            f"  Timeout:    {self.timeout}s",
        ]
        return "\n".join(lines)
