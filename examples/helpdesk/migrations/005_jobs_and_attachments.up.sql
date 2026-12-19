-- Work for later, and files.
--
-- jobs is the queue and the outbox at once: a service writes a job in the same transaction
-- as the change it is about, so a job exists exactly when its change was committed. The
-- worker takes due jobs with `for update skip locked` (several workers never take the
-- same one) for a lease; a job whose worker died is taken again when its lease ends.
create table jobs (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    kind text not null,
    payload text not null,
    run_at timestamptz not null default now(),
    attempts integer not null default 0,
    locked_until timestamptz,
    last_error text,
    done_at timestamptz,
    failed_at timestamptz,
    created_at timestamptz not null default now()
);
create index jobs_due on jobs (run_at, id) where done_at is null and failed_at is null;

-- An image a customer or an agent sent in a conversation. The bytes are in the file store
-- (a folder, or S3), under original_key; thumb_key is set by the worker.
create table attachments (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    conversation_id bigint not null references conversations(id) on delete cascade,
    author_kind text not null check (author_kind in ('customer', 'agent')),
    author_name text not null,
    filename text not null,
    content_type text not null,
    size integer not null,
    width integer not null,
    height integer not null,
    original_key text not null,
    thumb_key text,
    created_at timestamptz not null default now()
);
create index attachments_conversation on attachments (conversation_id, id);

do $$
begin
    execute 'grant select, insert, update, delete on jobs, attachments to helpdesk_app';
    execute format('grant usage, select on all sequences in schema %I to helpdesk_app', current_schema());
end
$$;

alter table jobs enable row level security;
alter table attachments enable row level security;
create policy tenant_only on jobs to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
create policy tenant_only on attachments to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
