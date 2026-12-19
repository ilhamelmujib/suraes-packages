create table notes (
    id bigserial primary key,
    owner_id bigint not null references users(id) on delete cascade,
    title text not null,
    body text not null default '',
    done boolean not null default false,
    created_at timestamptz not null default now()
);
create index notes_owner on notes(owner_id, id);
