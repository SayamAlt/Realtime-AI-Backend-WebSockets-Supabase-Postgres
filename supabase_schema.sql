create table sessions (
    session_id text primary key,
    user_id text,
    start_time timestamptz default now(),
    end_time timestamptz,
    duration_seconds integer,
    summary text
);

create table session_events (
    id bigserial primary key,
    session_id text references sessions(session_id),
    event_type text,
    content text,
    created_at timestamptz default now()
);