-- A conversation with a customer is the ticket: it has a status and an assignee.
create table customers (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    name text not null,
    email text not null,
    created_at timestamptz not null default now(),
    unique (tenant_id, email)
);

create table conversations (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    customer_id bigint not null references customers(id) on delete cascade,
    subject text not null,
    -- open: waits for an agent; pending: waits for the customer; resolved: done
    status text not null default 'open' check (status in ('open', 'pending', 'resolved')),
    assignee_id bigint references agents(id) on delete set null,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);
create index conversations_tenant_status on conversations(tenant_id, status, updated_at desc);

create table messages (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    conversation_id bigint not null references conversations(id) on delete cascade,
    -- customer, agent
    author_kind text not null check (author_kind in ('customer', 'agent')),
    author_id bigint not null,
    author_name text not null,
    body text not null,
    created_at timestamptz not null default now()
);
create index messages_conversation on messages(conversation_id, id);
