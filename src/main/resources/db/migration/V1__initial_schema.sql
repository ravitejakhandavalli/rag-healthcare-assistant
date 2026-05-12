create table app_users (
    id uuid primary key,
    email varchar(320) not null unique,
    password_hash varchar(255) not null,
    full_name varchar(160) not null,
    role varchar(40) not null,
    enabled boolean not null,
    created_at timestamp with time zone not null
);

create table rag_interactions (
    id uuid primary key,
    user_id uuid not null references app_users(id),
    question text not null,
    answer text not null,
    created_at timestamp with time zone not null
);

create table documents (
    id uuid primary key,
    user_id uuid not null references app_users(id),
    title varchar(240) not null,
    content text not null,
    status varchar(40) not null,
    created_at timestamp with time zone not null
);

create table audit_events (
    id uuid primary key,
    actor varchar(320) not null,
    action varchar(120) not null,
    resource varchar(160) not null,
    outcome varchar(40) not null,
    ip_address varchar(80),
    created_at timestamp with time zone not null
);
