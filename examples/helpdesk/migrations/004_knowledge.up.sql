-- The knowledge base of each tenant: articles, cut into chunks with a vector (for meaning)
-- and a tsvector (for words). The same two walls as the other tables: every query says
-- `tenant_id = …`, and row-level security hides other tenants from helpdesk_app.

-- pgvector lives in `public`, so that every schema of the database sees its type and
-- operators (the search_path of the app ends with public).
create extension if not exists vector schema public;

create table articles (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    title text not null,
    body text not null,
    author_id bigint references agents(id) on delete set null,
    created_at timestamptz not null default now()
);
create index articles_tenant on articles (tenant_id, id);

-- 256 numbers per chunk: the fake model makes 256, and OpenAI's embedding models are
-- asked for 256 (`dimensions`), a sixth of the size for most of the quality.
create table chunks (
    id bigserial primary key,
    tenant_id bigint not null references tenants(id) on delete cascade,
    article_id bigint not null references articles(id) on delete cascade,
    position integer not null,
    text text not null,
    embedding vector(256) not null,
    words tsvector generated always as (to_tsvector('simple', text)) stored
);
-- One HNSW index for every tenant. A search filters it by tenant, and the index alone
-- would give its 40 nearest of all tenants, then drop the others': a small tenant would
-- find nothing (measured: 0 rows of 8 for a tenant with 1 chunk in 1000). Iterative scans
-- (pgvector 0.8+) keep reading the index until there are enough rows of the tenant; they
-- are off by default in 0.8 and on in 1.0, so searches set them (knowledge/store.sur).
create index chunks_embedding on chunks using hnsw (embedding vector_cosine_ops);
create index chunks_words on chunks using gin (words);
create index chunks_tenant on chunks (tenant_id);

do $$
begin
    execute format('grant select, insert, update, delete on articles, chunks to helpdesk_app');
    execute format('grant usage, select on all sequences in schema %I to helpdesk_app', current_schema());
end
$$;

alter table articles enable row level security;
alter table chunks enable row level security;
create policy tenant_only on articles to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
create policy tenant_only on chunks to helpdesk_app
    using (tenant_id = current_setting('app.tenant_id', true)::bigint);
