# Changelog

## 0.1.0

The first version, for the API of 2026-09-30.

- Checkout pages, the customer portal, payments, refunds, customers, prices and subscriptions.
- `event`: webhooks whose signature and age are checked.
- `get`, `post`, `delete` and `each` for the rest of the API.
- Requests are sent again after broken connections, each payment once.
- `amount` and `amountText` for currencies with no, two and three decimals.
