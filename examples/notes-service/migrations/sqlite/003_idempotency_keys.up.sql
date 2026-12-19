-- The answers kept for requests sent with an Idempotency-Key, for a day.
create table idempotency_keys (
    owner_id integer not null references users(id) on delete cascade,
    key text not null,
    fingerprint text not null,
    status integer not null default 0,
    body text not null default '',
    created_at text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    primary key (owner_id, key)
);
create index idempotency_keys_created on idempotency_keys(created_at);
