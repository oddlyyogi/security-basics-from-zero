# Corkboard incident runbook

## Detect
- Run `python -m tools.detect` every few minutes; an ALERT pages on-call.
- Check the log chain with `python -m tools.verify_log` before trusting it.

## Respond
1. Write down the time (UTC), who is handling it, and what was seen.
2. Contain: throttle or block the address, lock the targeted accounts.
3. Preserve evidence: copy logs/security.jsonl before changing anything.
4. If a secret may be exposed, rotate it now, then investigate.
5. Tell the people affected, in plain words.

## Recover
- Restore from a signed backup, verify the signature first.
- Watch the alerts for a week for the same pattern.

## Learn
- Blameless postmortem within five working days.
- Every action item gets an owner and a date.
