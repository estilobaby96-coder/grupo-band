# Grupo Band - ERP Imobiliário (Senior Edition)

Professional ERP for **Grupo Band Bandeirantes**, designed with a centralized cloud-first architecture and unified design language.

## 🏗️ Architecture (Monorepo)

- `/apps`
  - `/admin`: Desktop-first management system (CustomTkinter).
  - `/operacional`: Field/Office operational system (CustomTkinter).
  - `/corretor`: Cloud-native API & Web Interface for mobile brokers (FastAPI).
  - `/gerencial`: Strategic BI and VPL analytics dashboard.
- `/core`
  - `/database`: Connection pooling for Neon PostgreSQL.
  - `/auth`: Shared JWT and password hashing logic.
  - `/services`: Unified logic for inventory, sales, and commissions.
- `/tools`: Administration scripts, tunnels, and security audits.

## 🚀 Tech Stack

- **Backend**: Python 3.12+, FastAPI.
- **Frontend**: HTML5/JS (Glassmorphism), CustomTkinter (Desktop).
- **Database**: PostgreSQL (Neon Cloud).
- **Security**: JWT, Bcrypt, Pentest Validated.

## 🛡️ Security First

- Mandatory **SQL Injection** protection on all services.
- Protected by **Security Gate** (middleware).
- JWT signed with HS256 and ENV-based keys.

## 📖 Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` with `NEON_URL` and `SECRET_KEY`.
3. Run the desired app from its folder.

---
© 2025 Grupo Band Bandeirantes. All rights reserved.
