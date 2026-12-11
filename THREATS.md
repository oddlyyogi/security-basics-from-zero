# Corkboard threat list

Scope: Corkboard v0 on 127.0.0.1:5055, its database file and its log.

| STRIDE | Where | Threat | Status |
|---|---|---|---|
| I | users table | passwords stored in plain text | fixed: argon2id + tests |
| E | /admin | members could open the admin page | fixed + tested |
| S | /login | unlimited guessing, no second factor | fixed: 5 tries per 15 min, TOTP, passkeys |
| T | session cookie | hard-coded secret key, forged cookies | fixed: random key outside the code |
| D | /notes | no size limit on notes | fixed: 2,000 chars, 1 MB requests |
| I | network | plain HTTP, readable on the wire | fixed: HTTPS (TLS 1.3) + HSTS |
| S | passwords | common and short passwords accepted | check written |
| I | notes table | private notes readable in the db | fixed: AES-GCM |
| T | notes table | sealed note moved to another owner | fixed: AAD |
| I | notes.key | key file sits next to the db | open |
| T | backups | a tampered backup is restored as if it were ours | fixed: RSA-PSS signature checked first |
| S | office sync | a key swapped in the middle (man in the middle) | fixed: Ed25519-signed key shares |
| S | admin tools | anyone who reaches the port can try to sign in | option: mutual TLS (client certificates) |
| I | network (future) | recorded traffic decrypted later by a quantum computer | fixed: hybrid X25519MLKEM768 only |
| I | session cookie | cookie readable by scripts or sent over HTTP | fixed: __Host-, Secure, HttpOnly, SameSite=Lax |
| S | phishing | a look-alike site collects passwords and codes | fixed for passkey users: origin-bound |
| E | /api tokens | unsigned tokens accepted | fixed: HS256, aud, iss, exp |
| I | /api/notes/<id> | other notes read by id | fixed: owner check |
| S | OAuth code | stolen authorization code redeemed | fixed: PKCE S256 |
| I | /search | SQL injection reads users | fixed: parameterized query |
| E | /admin/ping | shell command injection | fixed: ip check, no shell |
| T | notes | stored XSS runs in others' browsers | fixed: escape + CSP |
| T | /notes/<id>/delete | CSRF | fixed: POST, token, Sec-Fetch-Site |
| I | /preview | SSRF reaches internal services | fixed: allow-list |
| E | /notes/import | pickle runs attacker code | fixed: JSON + validation |
| I | debug mode | debugger console runs code | fixed: no --debug |
| E | dependencies | known-vulnerable versions | check: pip-audit |
| I | git history | committed key stays in history | fixed: rotated, env |
| T | releases | swapped download installed | fixed: cosign signature |
| E | container | root, secrets baked in | fixed: non-root, mounts |
| E | /summary | injected note steers the AI | fixed: no tools, data only |
| R | server log | no record of who did what | fixed: JSON log, hash chain |
| I | logs | passwords written into logs | fixed: secret fields refused |
| D | detection | attacks go unnoticed | fixed: alerts for T1110 |
