# Security Basics from Zero: security-basics-from-zero

[![ci](https://github.com/oddlyyogi/security-basics-from-zero/actions/workflows/ci.yml/badge.svg)](https://github.com/oddlyyogi/security-basics-from-zero/actions/workflows/ci.yml)

The code for the **Security Basics** video course. One small, deliberately vulnerable web app, **Corkboard** (a team
noticeboard in Python, Flask and SQLite), grows chapter by chapter. Every chapter breaks a real hole in it, on our own
machine only, and then fixes it with tests: password storage, encryption, signatures, TLS, post-quantum key exchange,
sessions and passkeys, tokens and access control, injection, SSRF and friends, secrets and the supply chain, AI features,
and finally logging, detection and incident response.

> **Run it only on your own machine.** Corkboard listens on 127.0.0.1 and the attack scripts in `attacks/` only target
> 127.0.0.1. Attacking systems you do not own, without written permission, is illegal in most countries.

The root of this repository is the newest version of Corkboard. Each chapter's finished project is in [`chapters/`](chapters).

| # | Chapter | Folder |
|---|---------|--------|
| 1 | Think Like an Attacker | [chapters/01-think-like-an-attacker](chapters/01-think-like-an-attacker) |
| 2 | Hashes, Salts and Passwords | [chapters/02-hashes-salts-and-passwords](chapters/02-hashes-salts-and-passwords) |
| 3 | Lock Data With Shared Keys | [chapters/03-lock-data-with-shared-keys](chapters/03-lock-data-with-shared-keys) |
| 4 | How RSA Really Works | [chapters/04-how-rsa-really-works](chapters/04-how-rsa-really-works) |
| 5 | Agree on Secrets in Public | [chapters/05-agree-on-secrets-in-public](chapters/05-agree-on-secrets-in-public) |
| 6 | What HTTPS Actually Checks | [chapters/06-what-https-actually-checks](chapters/06-what-https-actually-checks) |
| 7 | Will Quantum Break Encryption? | [chapters/07-will-quantum-break-encryption](chapters/07-will-quantum-break-encryption) |
| 8 | Prove Who You Are | [chapters/08-prove-who-you-are](chapters/08-prove-who-you-are) |
| 9 | Tokens, OAuth and Access | [chapters/09-tokens-oauth-and-access](chapters/09-tokens-oauth-and-access) |
| 10 | Break and Fix Injection | [chapters/10-break-and-fix-injection](chapters/10-break-and-fix-injection) |
| 11 | More Holes Attackers Love | [chapters/11-more-holes-attackers-love](chapters/11-more-holes-attackers-love) |
| 12 | Keep Secrets Out of Code | [chapters/12-keep-secrets-out-of-code](chapters/12-keep-secrets-out-of-code) |
| 13 | When AI Writes Your Code | [chapters/13-when-ai-writes-your-code](chapters/13-when-ai-writes-your-code) |
| 14 | Notice the Attack, Then Respond | [chapters/14-notice-the-attack-then-respond](chapters/14-notice-the-attack-then-respond) |

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

Each chapter folder works the same way: `cd chapters/02-hashes-salts-and-passwords`, install its requirements and run its tests.
Some chapters create keys, certificates or databases when you follow along; those are never committed.

## License

MIT
