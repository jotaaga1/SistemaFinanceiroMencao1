CREATE TABLE action_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action VARCHAR(80) NOT NULL,
    details VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL
);

CREATE TABLE resource_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(80) NOT NULL UNIQUE,
    description VARCHAR(255)
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL
);

CREATE TABLE resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    value DECIMAL(10,2) NOT NULL CHECK (value >= 0),
    classification TEXT NOT NULL CHECK (classification IN ('entrada', 'saida')),
    resource_type_id INTEGER NOT NULL,
    FOREIGN KEY (resource_type_id) REFERENCES resource_types (id)
);

CREATE TABLE reservations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    resource_id INTEGER NOT NULL,
    starts_at DATETIME NOT NULL,
    ends_at DATETIME NOT NULL,
    note VARCHAR(255),
    created_at DATETIME NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (resource_id) REFERENCES resources (id)
);