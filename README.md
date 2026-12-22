# SmartDine — Multi-Restaurant QR Ordering Platform

SmartDine is a Flask + SQLite demonstration project for restaurants. Guests scan a table-specific QR code, browse that restaurant's digital menu, place an order, and track its status. Staff use separate waiter and kitchen workspaces, while the admin dashboard summarizes restaurant activity.

## Included demo restaurants

| Restaurant | Slug | Tables |
|---|---|---:|
| SmartDine Demo Restaurant | `demo-restaurant` | 30 |
| Royal Kitchen | `royal-kitchen` | 25 |

Each restaurant has its own menu, Wi-Fi label, orders, staff pages, and QR gallery.

## Features

- Multi-restaurant landing page and restaurant-specific menus.
- Table-aware customer menu and cart/order placement.
- Unique QR code image for every restaurant/table combination.
- QR gallery with individual PNG downloads and a print-friendly layout.
- Order tracking page.
- Waiter workspace and one-click waiter-call requests.
- Kitchen workspace for incoming orders and status updates.
- Admin dashboard with order count, served sales, active tables, and recent orders.
- Restaurant-specific guest Wi-Fi information endpoint.
- Dark interface with gold accents.

## Requirements

- Python 3.10 or newer
- pip
- Internet access is not needed to run locally after dependencies are installed.

## Windows setup (PowerShell)

Open PowerShell in the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks virtual-environment activation, run the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open **https://smartdine-restaurant-management-system.onrender.com** in your browser. The SQLite database (`smartdine.db`) is created/initialized when `app.py` starts.

## Explore Demo Hub

Open **https://smartdine-restaurant-management-system.onrender.com/explore** (or click **✦ Explore All Features** on the home page). This is the central evaluator-facing page: it links to both restaurants and their QR galleries, customer menus, kitchen dashboards, waiter workspaces, and admin dashboards. It also explains the complete sample demo workflow.

## Main routes

| Purpose | Route |
|---|---|
| Choose a restaurant | `/` |
| Central Explore Demo Hub | `/explore` |
| SmartDine customer menu | `/r/demo-restaurant` |
| Royal Kitchen customer menu | `/r/royal-kitchen` |
| Example table-specific menu | `/r/demo-restaurant?table=12` |
| SmartDine waiter workspace | `/r/demo-restaurant/waiter` |
| SmartDine kitchen workspace | `/r/demo-restaurant/kitchen` |
| SmartDine admin dashboard | `/r/demo-restaurant/admin` |
| SmartDine QR gallery | `/r/demo-restaurant/qr-gallery` |
| Royal Kitchen QR gallery | `/r/royal-kitchen/qr-gallery` |
| Health check | `/health` |

Replace `demo-restaurant` with `royal-kitchen` to open the equivalent Royal Kitchen staff pages. The QR gallery creates 30 SmartDine codes or 25 Royal Kitchen codes. Each QR points to the matching restaurant and table number.

## QR codes on a live deployment

The QR image encodes the URL of the server that generated it. For local testing, it will point to your local address and can only be opened from devices that can reach that computer. For real restaurant use, deploy the app to a public HTTPS host first, open the QR gallery on that deployed website, then download/print those QR images. Do not print localhost QR codes for customers.

## Project structure

```text
SmartDine/
├── app.py
├── requirements.txt
├── README.md
├── app_backup.py
├── templates/
│   ├── admin.html
│   ├── base.html
│   ├── index.html
│   ├── kitchen.html
│   ├── qr_gallery.html
│   ├── restaurants.html
│   ├── explore.html
│   ├── track.html
│   └── waiter.html
└── static/
    └── style.css
```

## Important demo limitations

This is a college-project MVP, not a production-ready restaurant SaaS. The demo uses a development secret key and does not yet implement staff authentication/role permissions, CSRF protection, online payment processing, email receipts, production database migrations, backups, or hardened multi-tenant security. Before commercial use, configure secure environment-based secrets, authentication and authorization, CSRF protection, HTTPS, persistent production storage, monitoring, backups, and a payment provider. Update restaurant menus, table counts, and Wi-Fi labels in the `RESTAURANTS` configuration in `app.py`.

## Premium Command-Center Theme
The interface now uses a consistent midnight-navy, coral and warm-cream visual system inspired by modern AI command-center dashboards. The shared `static/premium.css` stylesheet updates the Explore hub, customer menu, QR gallery and staff/admin pages while leaving application routes, database logic and ordering workflows unchanged. Use the **Explore** link in the top navigation to open the central demo hub.

