# Changelog

## [1.2.1] - 2026-12-28

### Fixed

- Stylesheet links carry a hash of the files' contents, so a deploy that changes `tokens.css` or `styles.css` is never paired with a cached old copy from the browser or the CDN.

## [1.2.0] - 2026-12-28

### Changed

- The frontend is rebuilt without Bootstrap. Two stylesheets: `tokens.css` with every colour, font, size, and space, and a dark theme that redefines the same names, and `styles.css` for the components. Serif headings, hairline rules instead of cards, tabular figures, a status dot instead of a pill. Chart.js is pinned to 4.4.7 and reads its colours from the tokens.
- The dashboard shows order status as a ruled list with proportional bars, and the headline figures as one ruled row.
- The home page describes what the application does and how imports attach orders to customers. The sample figures it used to show are gone.
- Dates are ISO (2026-12-28). Money has thousands separators.
- The customer list no longer prints "None" for a customer without a company.

### Added

- Security headers on every response: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, and `Strict-Transport-Security` in production. Two tests cover them.
- 404 and 500 pages in the site's layout. The 500 handler rolls back the session first.

### Removed

- `templates/index.html`, an older dashboard that no route rendered.

## [1.1.0] - 2026-12-28

### Fixed

- Creating or editing an order with a number another account already uses hit the table-wide unique constraint and failed with a server error. The form now reports the number as unavailable.
- Production sessions set `Secure`, `HttpOnly`, and `SameSite=Lax` on the cookie.

### Added

- A pytest suite of 25 tests: signup and password rules, login, logout, the reset-token round trip, anonymous redirects, cross-account 404s for customers and orders, the customer picker on the order form, customer deletion with orders, customer and order imports with every row-level error, bad files, and dashboard totals from a second account's view.
- CI running the suite on every push.

### Changed

- README rewritten around data isolation, imports, and tests. The GitHub description no longer says production-ready.

## [1.0.0] - 2026-06-10

Deployed version at businessdashboard.shop: accounts with password reset, customers, orders, CSV and JSON import, dashboard.
