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
| 2 | Hashes, Salts and Passwords | coming soon |
| 3 | Lock Data With Shared Keys | coming soon |
| 4 | How RSA Really Works | coming soon |
| 5 | Agree on Secrets in Public | coming soon |
| 6 | What HTTPS Actually Checks | coming soon |
| 7 | Will Quantum Break Encryption? | coming soon |
| 8 | Prove Who You Are | coming soon |
| 9 | Tokens, OAuth and Access | coming soon |
| 10 | Break and Fix Injection | coming soon |
| 11 | More Holes Attackers Love | coming soon |
| 12 | Keep Secrets Out of Code | coming soon |
| 13 | When AI Writes Your Code | coming soon |
| 14 | Notice the Attack, Then Respond | coming soon |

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
