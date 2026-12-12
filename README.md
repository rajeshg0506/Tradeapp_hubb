# TradeApps Hub

**Tagline:** *Every Trading App. One Place.*

TradeApps Hub is a full-stack trading application directory built with **Flask**, **MySQL**, **Bootstrap 5**, **Font Awesome**, and **JavaScript**. Visitors can discover trading platforms across 8 categories, search and filter dynamically, view detailed platform profiles, save Favorites locally, and open official websites and download portals in one click—with zero registration required.

---

## Key Features

- **Public Directory (No Login Required):**
  - Premium dark-navy and white fintech UI (`Inter` & `Plus Jakarta Sans` typography).
  - Hero search bar + Quick Search modal + dynamic AJAX live search & filters (`/applications`).
  - Filter by **Category** (8 trading categories) and **Platform** (`Android`, `iOS`, `Windows`, `macOS`, `Web`), and sort by **Most Popular**, **Alphabetical**, or **Recently Added**.
  - Dedicated application details pages (`/applications/<slug>`) showing only available official platform downloads.
  - Browser `localStorage` Favorites (`/favorites`) and Web Share / clipboard sharing.
  - Legal & compliance pages: About Us, Contact Us (persisted to MySQL), Privacy Policy, Terms and Conditions, and Disclaimer.
  - SEO-ready: semantic slugs, meta tags, `/sitemap.xml`, `/robots.txt`, and custom `404.html`.
- **Secure Admin Panel (`/admin`):**
  - Password-hashed admin login (`werkzeug.security`), HTTP-only session cookies, and CSRF token validation.
  - Dashboard KPIs + Chart.js category distribution chart + recent contact messages.
  - Full CRUD for Applications and Categories, logo upload validation (`PNG`, `JPG`, `JPEG`, `WEBP`, `SVG`), strict HTTP/HTTPS URL validation, and an explicit live-link verification tool (`/admin/verify-url`) so links are never auto-marked verified without checking.
- **Google AdSense Ready:**
  - Configurable `ADSENSE_ENABLED`, `ADSENSE_PUBLISHER_ID`, and per-slot IDs via `.env`.
  - Clearly labeled, non-deceptive responsive ad containers in Hero, Homepage In-Feed, Categories, Application Details, and Footer.
  - Built-in `/ads.txt` endpoint.

---

## Project Structure

```text
tradeapps_hub/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── README.md
├── database/
│   ├── db_connection.py
│   ├── repository.py
│   ├── schema.sql
│   └── seed_data.py
├── routes/
│   ├── home_routes.py
│   ├── category_routes.py
│   ├── application_routes.py
│   └── admin_routes.py
├── scripts/
│   ├── init_db.py
│   └── create_admin.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── categories.html
│   ├── applications.html
│   ├── app_details.html
│   ├── favorites.html
│   ├── about.html
│   ├── contact.html
│   ├── privacy.html
│   ├── terms.html
│   ├── disclaimer.html
│   ├── 404.html
│   ├── partials/
│   │   ├── ad_slot.html
│   │   ├── app_card.html
│   │   └── app_grid.html
│   └── admin/
│       ├── base_admin.html
│       ├── login.html
│       ├── dashboard.html
│       ├── applications.html
│       ├── add_application.html
│       └── categories.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/logos/
├── utils/
│   ├── security.py
│   └── validators.py
└── tests/
    ├── conftest.py
    ├── test_app.py
    └── test_validators.py
```

---

## Local Installation Instructions

### 1. Prerequisites
- Python 3.11+
- MySQL Server 8.0+

### 2. Clone & Create Virtual Environment
```powershell
cd f:\Tradeapp_hub
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and update your secrets and MySQL password:
```powershell
copy .env.example .env
```
Edit `.env`:
- `SECRET_KEY`: generate a strong random key (e.g., `python -c "import secrets; print(secrets.token_hex(32))"`).
- `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE=tradeapps_hub`.

### 4. Initialize MySQL Database & Seed Initial Catalog
Ensure your MySQL 8.0 service is running, then run:
```powershell
python scripts/init_db.py
```
This creates the `tradeapps_hub` database and all tables (`admins`, `categories`, `applications`, `app_categories`, `app_downloads`, `contact_messages`) from `database/schema.sql`, and seeds the verified categories and trading applications.

*(Alternatively, you can import `database/schema.sql` directly in MySQL Workbench or `mysql -u root -p < database/schema.sql`.)*

---

## Admin Setup Instructions

1. **Option A — Automatic via `.env` during `init_db.py`:**
   Set `ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` in `.env` before running `python scripts/init_db.py`. Remove `ADMIN_PASSWORD` from `.env` afterward if desired.
2. **Option B — Interactive CLI (Recommended for production):**
   ```powershell
   python scripts/create_admin.py
   ```
3. Visit `http://127.0.0.1:5000/admin/login` and sign in with your admin username and password.

---

## Website Run Commands

### Development Server
```powershell
.venv\Scripts\activate
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

### Running Automated Tests
```powershell
.venv\Scripts\pytest.exe -v
```

---

## Google AdSense & `ads.txt` Integration Guide

1. **Apply for Google AdSense** once your site is deployed on a public HTTPS domain with all legal pages (`/about`, `/contact`, `/privacy-policy`, `/terms`, `/disclaimer`) accessible.
2. **Locate your Publisher ID** (format: `ca-pub-1234567890123456`) and create responsive Display Ad units in your AdSense console for:
   - `ADSENSE_SLOT_HERO` (below Hero search bar)
   - `ADSENSE_SLOT_INFEED` (between homepage/category sections)
   - `ADSENSE_SLOT_DETAILS` (below official download links on app details pages)
   - `ADSENSE_SLOT_FOOTER` (above the site footer)
3. **Update `.env`:**
   ```env
   ADSENSE_ENABLED=True
   ADSENSE_PUBLISHER_ID=ca-pub-1234567890123456
   ADSENSE_SLOT_HERO=1111111111
   ADSENSE_SLOT_INFEED=2222222222
   ADSENSE_SLOT_DETAILS=3333333333
   ADSENSE_SLOT_FOOTER=4444444444
   ```
4. **Verify `ads.txt`:**
   TradeApps Hub automatically serves `/ads.txt` using your configured `ADSENSE_PUBLISHER_ID`:
   ```text
   google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0
   ```
   Confirm `https://yourdomain.com/ads.txt` returns HTTP 200 after deployment.

---

## Production Deployment Guide

1. **Environment:** Set `FLASK_ENV=production`, `FLASK_DEBUG=False`, a strong `SECRET_KEY`, and your production `SITE_URL` (e.g., `https://tradeappshub.com`).
2. **WSGI Server:**
   - **Linux:** Run with Gunicorn (`pip install gunicorn`):
     ```bash
     gunicorn -w 4 -b 127.0.0.1:8000 "app:create_app()"
     ```
   - **Windows Server:** Run with Waitress (`pip install waitress`):
     ```powershell
     waitress-serve --listen=127.0.0.1:8000 --call app:create_app
     ```
3. **Reverse Proxy & HTTPS:** Place **Nginx** or **Caddy** in front of the WSGI server with TLS certificates (Let's Encrypt) and forward `Host`, `X-Forwarded-For`, and `X-Forwarded-Proto`.
4. **MySQL Security:** Use a dedicated least-privilege MySQL user (`SELECT, INSERT, UPDATE, DELETE` on `tradeapps_hub.*`) rather than `root`.
