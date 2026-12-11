CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'member',
  totp_secret TEXT
);
CREATE TABLE notes (
  id INTEGER PRIMARY KEY,
  owner INTEGER NOT NULL REFERENCES users(id),
  body TEXT NOT NULL,
  private INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE login_failures (
  name TEXT PRIMARY KEY,
  count INTEGER NOT NULL,
  since REAL NOT NULL
);
CREATE TABLE passkeys (
  id BLOB PRIMARY KEY,
  owner INTEGER NOT NULL REFERENCES users(id),
  public_key BLOB NOT NULL,
  sign_count INTEGER NOT NULL
);
