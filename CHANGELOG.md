# Changelog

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
