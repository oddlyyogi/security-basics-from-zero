# Corkboard threat list

Scope: Corkboard v0 on 127.0.0.1:5055, its database file and its log.

| STRIDE | Where | Threat | Status |
|---|---|---|---|
| I | users table | passwords stored in plain text | fixed: argon2id + tests |
| E | /admin | members could open the admin page | fixed + tested |
| S | /login | unlimited guessing, no second factor | open |
| T | session cookie | hard-coded secret key, forged cookies | open |
| D | /notes | no size limit on notes | open |
| R | server log | no record of who did what | open |
| I | network | plain HTTP, readable on the wire | open |
| S | passwords | common and short passwords accepted | check written |
| I | notes table | private notes readable in the db | fixed: AES-GCM |
| T | notes table | sealed note moved to another owner | fixed: AAD |
| I | notes.key | key file sits next to the db | open |
| T | backups | tampered backup restored | fixed: RSA-PSS checked first |
| S | office sync | key swapped in the middle | fixed: signed key shares |
