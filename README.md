<div align="center">

# <img src="images/logo.svg" alt="Business Dashboard Logo" style="vertical-align: middle;">

[![CI](https://github.com/RichardOyelowo/Business-Dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/RichardOyelowo/Business-Dashboard/actions/workflows/ci.yml)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)](https://flask.palletsprojects.com/)

Customers, orders, bulk import, and a revenue dashboard for a small business. Flask, SQLAlchemy, WTForms, server-rendered Jinja. Each account sees only its own data.

[![Live Demo](https://img.shields.io/badge/live-businessdashboard.shop-success?style=for-the-badge)](https://businessdashboard.shop)

</div>

## What it does

- Sign up, log in, log out (POST only), and reset a password by email with a one-hour signed token.
- Customers: paginated list, create, edit, delete. A customer with orders cannot be deleted.
- Orders: paginated list, create, edit, delete. Status is one of pending, processing, completed, cancelled.
- Import customers or orders from CSV or JSON. Every row is validated first; a file with any bad row imports nothing and reports each problem by row number.
- Dashboard: totals, revenue, average order value, revenue by day, order status split, customer growth, top customers, and recent orders.

## Data isolation

```
User  1 ──< Customer  1 ──< Order
```

Orders have no `user_id`. Ownership is the join through the customer, and every customer or order query filters on it:

```python
Order.query.join(Customer).filter(Customer.user_id == user.id, Order.id == id).first_or_404()
```

A record that belongs to someone else returns 404, not 403, so its existence is not confirmed. The order form's customer choices are built from the current user's customers, and WTForms rejects a `customer_id` outside that list. The test suite asserts all of this from a second account's point of view.

`customer.email` and `order.order_number` are unique across the whole table, not per user. That is a schema decision from the first version and it has two consequences the code handles rather than hides: a second user cannot reuse an order number, and the form reports it as unavailable instead of failing on the database constraint; and the import validator can tell a user that an email "already belongs to another customer" without saying whose. Moving both constraints to `(user_id, column)` is the next schema change.

## Imports

`app/services/imports.py` parses the upload (CSV via `DictReader`, JSON as a list or a `{"customers": [...]}` wrapper), normalizes keys and values, and validates every row against the file and the database before anything is written. Order rows may name a customer that does not exist yet; when a `customer_name` is given the customer is created in the same transaction as the order, and the same new customer can be referenced by several rows in one file. Emails are normalized with `email_validator`.

Customer columns: `name`, `email`, `phone`, `company`.
Order columns: `order_number`, `customer_email`, `product`, `quantity`, `price`, `status`, plus `customer_name`, `customer_phone`, `customer_company` for a new customer.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY=change-me FLASK_ENV=development
flask --app run.py db upgrade      # or let SQLite create dev.db on first run
flask --app run.py run
```

Environment:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | session and reset-token signing |
| `DATABASE_URL` | SQLAlchemy URL, defaults to `sqlite:///dev.db` in development |
| `FLASK_ENV` | `production` turns on secure, HttpOnly, SameSite=Lax session cookies |
| `MAIL_SERVER`, `BUSINESS_DASHBOARD_EMAIL`, `BUSINESS_DASHBOARD_EMAIL_PASSWORD` | SMTP for reset emails, TLS on 587 |
| `GUNICORN_WORKERS`, `GUNICORN_TIMEOUT`, `GUNICORN_BIND` | read by `gunicorn.conf.py` |

Production runs `gunicorn --config gunicorn.conf.py run:app` behind HTTPS.

## Tests

```bash
pip install pytest
pytest
```

25 tests on an in-memory SQLite database, the same engine the deployed app uses. They cover signup and password rules, login case folding, logout, the reset-token round trip and a bad token, anonymous redirects, cross-account 404s for customers and orders, the customer picker on the order form, the cross-account duplicate order number, customer deletion with orders, customer and order imports including created customers and every row-level error, bad files, and dashboard totals from a second account's perspective. CI runs the suite on every push.

## Layout

```
app/
  __init__.py        app factory, loads g.user per request
  config.py          Development and Production configs
  auth/              signup, login, logout, reset; login_required
  routes/            index and dashboard, customers, orders, imports
  services/imports.py  parsing and validation for uploads
  forms/             WTForms with ownership-aware validators
  models/            User, Customer, Order
  templates/         Jinja pages; macros.html holds the field, money, and pager macros
  static/            tokens.css (every colour, font, size, space) and styles.css
tests/
```

## Frontend

Server-rendered Jinja with two stylesheets and no framework. `tokens.css` holds every colour, font, size, and space as a custom property, with a dark block that redefines the same names; `styles.css` uses the names and never a raw value. Pages are divided by hairlines rather than boxes. Headings are Newsreader, text is Schibsted Grotesk, both from Google Fonts. The dashboard's revenue and new-customer charts are Chart.js 4, pinned; order status is a plain list with proportional bars. Every response carries `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Permissions-Policy`, and production adds `Strict-Transport-Security`.

## Limitations

- Uniqueness of customer email and order number is global, see above.
- No search, filters, date ranges, or export.
- Mail settings are read at import time and missing values are printed, not raised.

## License

MIT
