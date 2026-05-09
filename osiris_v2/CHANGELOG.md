# OSIRIS v2.0 — Changelog

## v2.0.0 (2025)

### New Vulnerability Modules
- **Command Injection** — Content-based (19 payloads) + time-based blind detection (≥4.5s)
- **XXE Injection** — 6 payloads via POST with XML Content-Type; cloud metadata + file read patterns
- **Open Redirect** — 13 payloads × 20 common redirect parameter names; checks Location header
- **SSRF** — 14 cloud/internal payloads; detects AWS/GCP metadata, Redis, MySQL, MongoDB responses

### Core Improvements
- **Full type hints** on every function and method (PEP 484)
- **Timezone-aware UTC** via `datetime.now(timezone.utc)` — deprecated `utcnow()` removed
- **Exponential backoff retry** — configurable retries with jitter on every request
- **Connection pooling** — `TCPConnector` with DNS TTL cache (300s), shared across scan
- **No bare exceptions** — all `except` clauses catch specific exception types

### Advanced Scanning
- **Crawler / Spider** — async BFS crawler extracts links and forms up to `--crawl-depth N`
- **POST form fuzzing** — discovered forms are automatically fuzzed with all injection modules
- **Authentication** — `--cookie`, `--token` (Bearer), `--basic-auth` (Basic), `--header`
- **Custom payloads** — external files for SQLi, XSS, LFI, path wordlist via config
- **Rate limiting** — `--delay MS` with ±50% random jitter to avoid WAF fingerprinting

### Output & Reporting
- **HTML report** — dark-theme table with severity badges, bar chart, CVSS/OWASP columns
- **CSV export** — flat findings table for Excel/spreadsheet filtering
- **Verbosity levels** — `-v` (info), `-vv` (debug) with per-level console + file logging
- **Rich progress bar** — live bar during file bruteforce with elapsed time
- **Rotating log file** — `osiris.log` with 5 MB × 3 backup rotation

### Performance & Stability
- **Resume capability** — `pickle` state file; `--resume` continues interrupted scans
- **Module-level timeout overrides** — bruteforce gets its own timeout (default 8s)
- **Automatic concurrency tuning** — measures RTT and adjusts thread count
- **Memory-safe** — large responses truncated in storage; no full-body accumulation

### Configuration & Extensibility
- **YAML/JSON config** — `osiris_config.yaml` with profiles for fast/stealth/API modes
- **Module toggles** — disable any check in config or extend per-target
- **Proxy support** — HTTP and SOCKS5 via `--proxy` or config key

### Reporting
- **Risk scoring** — Critical/High/Medium/Low mapped per finding type
- **CVSS scores** — approximate scores per vulnerability class
- **OWASP Top 10 mapping** — each finding tagged (e.g. A03:2021, A10:2021)
- **PCI DSS mapping** — requirement reference per finding
- **Remediation text** — actionable fix guidance embedded in every finding

### Code Quality
- **Google-style docstrings** on all public classes and methods
- **PEP 8 / PEP 484** compliance throughout
- **Modular class structure** — `OutputManager`, `Crawler`, `ScanState`, `OsirisScanner`
- **Environment variable support** — headers/tokens sourced from env where appropriate

### New CLI Arguments
| Flag | Description |
|---|---|
| `--config FILE` | Load YAML/JSON configuration |
| `--crawl-depth N` | Spider depth (requires beautifulsoup4) |
| `--post-data "k=v"` | POST parameters to fuzz |
| `--cookie "name=val"` | Session cookie |
| `--header "Name: Val"` | Custom header (repeatable) |
| `--token TOKEN` | Bearer token |
| `--basic-auth user:pass` | HTTP Basic Auth |
| `--proxy URL` | HTTP/SOCKS proxy |
| `--delay MS` | Inter-request delay |
| `--timeout S` | Request timeout |
| `--retries N` | Retry count |
| `--html FILE` | HTML report output |
| `--csv FILE` | CSV report output |
| `--log FILE` | Log file path |
| `--resume` | Resume interrupted scan |
| `-v` / `-vv` | Verbosity level |
