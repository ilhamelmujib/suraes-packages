create table notes (
    id integer primary key,
    owner_id integer not null references users(id) on delete cascade,
    title text not null,
    body text not null default '',
    done integer not null default 0,
    created_at text not null default (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
create index notes_owner on notes(owner_id, id);
