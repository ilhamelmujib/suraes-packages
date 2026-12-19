-- The second wall between tenants. Every query of a request already says
-- `tenant_id = …`; on top of that, a request runs as the role helpdesk_app with
-- `app.tenant_id` set (platform/db.sur), and these policies hide every row of another
-- tenant from that role, so a query that forgets the filter still sees only its own.
--
-- The policies apply to helpdesk_app only: the role that owns the tables (the one the
-- app connects as) is not bound by them, and does what needs no tenant yet: migrations,
-- signing up, signing in, finding a tenant by its widget key.
do $$
begin
    if not exists (select from pg_roles where rolname = 'helpdesk_app') then
        create role helpdesk_app nologin;
    end if;
    execute format('grant usage on schema %I to helpdesk_app', current_schema());
    execute format('grant select, insert, update, delete on all tables in schema %I to helpdesk_app', current_schema());
    execute format('grant usage, select on all sequences in schema %I to helpdesk_app', current_schema());
    execute format('grant helpdesk_app to %I', current_user);
end
$$;

alter table agents enable row level security;
alter table customers enable row level security;
alter table conversations enable row level security;
alter table messages enable row level security;

create policy tenant_only on agents to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
create policy tenant_only on customers to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
create policy tenant_only on conversations to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
create policy tenant_only on messages to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
