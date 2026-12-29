-- The SQL of tenants and agents.
-- import modules.accounts.model.{AgentLogin}
-- import pkg.helpdesk_api.{Agent, Tenant}

-- createTenant(name, widgetKey) -> one Tenant
insert into tenants (name, widget_key) values (:name, :widgetKey) returning id, name, widget_key

-- removeTenant(id)
delete from tenants where id = :id

-- tenant(id) -> maybe Tenant
select id, name, widget_key from tenants where id = :id

-- tenantByWidgetKey(key) -> maybe Tenant
select id, name, widget_key from tenants where widget_key = :key

-- nil when the e-mail is taken (by an agent of any tenant: one sign-in per address).
-- createAgent(tenant, name, email, hash, role) -> maybe Agent
insert into agents (tenant_id, name, email, password_hash, role) values (:tenant, :name, :email, :hash, :role)
on conflict (email) do nothing
returning id, name, email, role

-- loginOf(email) -> maybe AgentLogin
select id, tenant_id, name, role, password_hash from agents where email = :email

-- agent(tenant, id) -> maybe Agent
select id, name, email, role from agents where tenant_id = :tenant and id = :id

-- agents(tenant) -> many Agent
select id, name, email, role from agents where tenant_id = :tenant order by name
