# Corkboard threat list

Scope: Corkboard v0 on 127.0.0.1:5055, its database file and its log.

| STRIDE | Where | Threat | Status |
|---|---|---|---|
| I | users table | passwords stored in plain text | fixed: argon2id + tests |
| E | /admin | members could open the admin page | fixed + tested |
| S | /login | unlimited guessing | fixed: throttle, TOTP, passkeys |
| T | session cookie | hard-coded secret key | fixed: random key file |
| D | /notes | no size limit on notes | open |
| R | server log | no record of who did what | open |
| I | network | plain HTTP, readable on the wire | fixed: HTTPS (TLS 1.3) + HSTS |
| S | passwords | common and short passwords accepted | check written |
| I | notes table | private notes readable in the db | fixed: AES-GCM |
| T | notes table | sealed note moved to another owner | fixed: AAD |
| I | notes.key | key file sits next to the db | open |
| T | backups | a tampered backup is restored as if it were ours | fixed: RSA-PSS signature checked first |
| S | office sync | a key swapped in the middle (man in the middle) | fixed: Ed25519-signed key shares |
| S | admin tools | anyone who reaches the port can try to sign in | option: mutual TLS (client certificates) |
| I | network (future) | recorded traffic decrypted later by a quantum computer | fixed: hybrid X25519MLKEM768 only |
| I | session cookie | readable by scripts, sent over HTTP | fixed: flags |
| S | phishing | look-alike site collects passwords | fixed: passkeys |
