# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **scrapling-skill** project - an adaptive web scraping framework based on D4Vinci/Scrapling. It provides tools for web page fetching, content extraction, intelligent data collection, screenshots, and data export (JSON/CSV).

## Commands

### Install Dependencies
```bash
pip install scrapling>=1.0.0 playwright>=1.40.0 pandas>=2.0.0
playwright install chromium  # Install Playwright browser
```

### Run Tests
```bash
python test_scrapling.py           # Basic functionality test
python test_hackernews.py         # Integration test with Hacker News
python test_scrapling_local.py    # Local file parsing test
python test_syntax.py             # Syntax validation
```

### Development
```bash
# Install dev dependencies
pip install pytest>=7.0.0 pytest-asyncio>=0.21.0

# Run pytest (when tests/ directory exists)
pytest
```

## Architecture

```
scrapling/
├── tools/                    # Core scraping modules
│   ├── fetch.py            # Web page fetching (static/stealth/dynamic modes)
│   ├── extract.py          # CSS/XPath content extraction
│   ├── auto.py             # Intelligent automatic data extraction
│   ├── screenshot.py       # Playwright-based screenshot capture
│   └── export.py           # JSON/CSV format conversion
├── pyproject.toml          # Python project configuration
├── SKILL.md                # Skill API documentation
└── test_*.py              # Test scripts
```

### Tool Modules

- **fetch.py**: Main entry point using `scrapling` library. Supports three modes:
  - `static`: Simple HTML requests via `Fetcher`
  - `stealth`: Anti-detection via `StealthyFetcher`
  - `dynamic`: JavaScript rendering via `DynamicFetcher` (Playwright)

- **extract.py**: Content extraction using CSS selectors with BeautifulSoup fallback

- **auto.py**: Automatic detection of common data structures (titles, links, lists, tables, images, nav, content)

- **screenshot.py**: Full-page or viewport screenshots via Playwright

- **export.py**: Bidirectional JSON/CSV conversion using pandas

### Key Implementation Notes

- Windows Python 3.13+ compatibility: Uses `WindowsSelectorEventLoopPolicy` for asyncio
- Dependency auto-installation: `_ensure_dependencies()` checks and installs `scrapling` on import failure
- Fallback strategy: If scrapling fails, falls back to `requests` + `BeautifulSoup`
- Type hints: Uses `typing.Optional`, `typing.Dict`, `typing.Any`, `typing.Union`

## Dependencies

```
scrapling>=1.0.0    # Core scraping framework
playwright>=1.40.0  # Browser automation
pandas>=2.0.0       # Data processing for CSV conversion
requests            # HTTP library (fallback)
beautifulsoup4     # HTML parsing (fallback)
```
