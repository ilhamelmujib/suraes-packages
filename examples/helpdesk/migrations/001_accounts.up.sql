-- Tenants (the companies that use the helpdesk) and their people.
create table tenants (
    id bigserial primary key,
    name text not null,
    -- what the chat widget on the company's site sends: public, not a secret
    widget_key text not null unique,
    created_at timestamptz not null default now()
);

create table agents (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    name text not null,
    email text not null unique,
    password_hash text not null,
    -- admin: also manages the agents; agent: answers the conversations
    role text not null check (role in ('admin', 'agent')),
    created_at timestamptz not null default now()
);
create index agents_tenant on agents(tenant_id);
