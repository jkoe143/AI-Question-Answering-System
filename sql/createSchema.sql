-- CS 480 Project: Phase 2

create table users (
    id serial primary key,
    username varchar(150) not null unique,
    email varchar(180) not null unique,
    password varchar(150) not null,
    created_at timestamp default current_timestamp,
    last_activity timestamp default current_timestamp
);

create table roles (
    id serial primary key,
    name varchar(40) not null unique,
    check (name in ('Admin', 'Curator', 'EndUser'))
);

create table documents (
    id serial primary key,
    title varchar(200) not null,
    doc_type varchar(100),
    source_url text,
    added_by integer not null,
    added_at timestamp default current_timestamp,
    processed boolean default false,
    foreign key (added_by) references users(id) on delete cascade
);

create table tags (
    id serial primary key,
    name varchar(100) not null unique
);

create table query_logs (
    id serial primary key,
    user_id integer not null,
    query_text text not null,
    asked_at timestamp default current_timestamp,
    k_returned integer,
    foreign key (user_id) references users(id) on delete cascade
);

-- Join table that connects tables USERS and ROLES since it is a M:N relationship
create table user_roles (
    user_id integer,
    role_id integer,
    granted_at timestamp default current_timestamp,
    primary key (user_id, role_id),
    foreign key (user_id) references users(id) on delete cascade,
    foreign key (role_id) references roles(id) on delete cascade
);

-- Join table that connects tables DOCUMENTS and TAGS since it is a M:N relationship
create table document_tags (
    document_id integer,
    tag_id integer,
    primary key (document_id, tag_id),
    foreign key (document_id) references documents(id) on delete cascade,
    foreign key (tag_id) references tags(id) on delete cascade
);

-- Join table that connects tables QUERY_LOGS and DOCUMENTS since it is a M:N relationship
create table query_documents (
    query_id integer,
    document_id integer,
    rank integer not null,
    score float,
    primary key (query_id, document_id),
    foreign key (query_id) references query_logs(id) on delete cascade,
    foreign key (document_id) references documents(id) on delete cascade
);

insert into roles (name) values 
    ('Admin'),
    ('Curator'),
    ('EndUser');