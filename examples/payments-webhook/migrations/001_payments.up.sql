-- Orders, the webhooks received, and the outbox of what other services must hear.

create table orders (
    id text primary key,                         -- the invoice number: INV-1001
    amount bigint not null check (amount > 0),   -- in cents: 4999 is USD 49.99
    currency text not null default 'USD',
    status text not null default 'pending',      -- pending, paid, failed, expired, refunded, review
    payment text,                                -- the gateway's id of the payment that paid it
    note text,                                   -- why it waits for a person (status review)
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

-- One row per webhook-id: the gateway sends the same id on every retry, so a second
-- delivery finds its row and changes nothing.
create table webhook_events (
    id text primary key,
    type text not null,
    invoice text,
    payload text not null,
    outcome text not null,                       -- what it did: paid, ignored: …, review: …
    received_at timestamptz not null default now()
);

-- Written in the transaction of the change; `payments-webhook relay` publishes it to NATS.
create table outbox (
    id bigserial primary key,
    subject text not null,
    payload text not null,
    created_at timestamptz not null default now(),
    attempts int not null default 0,
    next_at timestamptz not null default now(),
    locked_until timestamptz,
    sent_at timestamptz,
    dead_at timestamptz,                         -- gave up: `payments-webhook retry` sends it again
    last_error text
);
create index outbox_due on outbox (next_at, id) where sent_at is null and dead_at is null;
