-- pgvector lives in `public`, so that every schema of the database sees its type and
-- operators (the search_path of the app ends with public).
create extension if not exists vector schema public;

create table documents (
    id bigserial primary key,
    name text not null unique,
    created_at timestamptz not null default now()
);

-- 256 numbers per chunk: the fake model makes 256, and OpenAI's embedding models are
-- asked for 256 (`dimensions`), a sixth of the size for most of the quality.
create table chunks (
    id bigserial primary key,
    document_id bigint not null references documents(id) on delete cascade,
    position integer not null,
    text text not null,
    embedding vector(256) not null,
    words tsvector generated always as (to_tsvector('simple', text)) stored
);
create index chunks_embedding on chunks using hnsw (embedding vector_cosine_ops);
create index chunks_words on chunks using gin (words);
