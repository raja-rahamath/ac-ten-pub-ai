# ac-ten-pub-ai

Tenant Public AI Bot for tenant landing pages.

## Overview

AI chatbot for tenant public landing pages that:
- Answers questions about tenant's services
- Provides business info (hours, location, contact)
- Does NOT access customer-specific data
- No authentication required

## Port

- **8002** (Development)

## Tech Stack

- Python + FastAPI
- Anthropic Claude API
- Tenant context via subdomain/header

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m src.main
```

## Related Repos

| Repo | Description |
|------|-------------|
| ac-ten-web | Tenant Web Apps |
| ac-ten-api | Tenant API |
