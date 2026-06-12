# copy-spec.json — schema and distillation guide

The contract `scripts/copy_gate.py` enforces. One spec per project, produced at
stage 1 of the checklist, kept next to the project's design spec.

## Schema

```json
{
  "keys": {
    "<dot.scoped.key>": {"max_chars": 140}
  },
  "banned_phrases": ["passionate", "seamless"],
  "allowed_numbers": ["7", "2024"],
  "contact_allowlist": ["example.com"]
}
```

- **keys** — every copy key the build consumes, nothing else. Source: the design
  spec's copy-key manifest (e.g. a DESIGN.md "Copy Keys" section and its layout
  boards). `max_chars` is the display ceiling stated on the board; where a board
  states no budget, derive one from the tightest sibling slot and record the
  derivation in a `_derived_budgets` note (extra top-level fields are ignored by
  the engine and exist for humans).
- **banned_phrases** — case-insensitive substrings. Seed with the house slop
  lexicon, then add whatever the project's voice contract forbids. A phrase that
  is sourced language from the subject's own record does not belong here — the
  whitelist of facts outranks the banlist of style.
- **allowed_numbers** — every digit-run that may legally appear in copy. Build it
  by listing each sourced fact (years of experience, employment ranges, counts,
  issue numbers) and decomposing into the digit-runs the regex `\d+` will see:
  "2018–23" contributes "2018" and "23". If a draft needs a number not on the
  list, the number is unsourced — fix the claim, not the list.
- **contact_allowlist** — bare domains allowed to appear as labels (e.g. the
  site's own brand domain). Emails, profile URLs, and phone numbers are never
  allowlisted; they render from the canonical source at build time.

## copy.md format the engine parses

```markdown
# Title — provenance preamble (free text above the first key)

## Section heading (organizational, resets the current key)

### hero.sub
The value. Continuation lines are joined with single spaces.
```

Everything after the first `### key` heading must belong to a key: a stray prose
line FAILs C1 as unkeyed content. HTML comments are ignored. A key appearing
twice FAILs. Values are whitespace-collapsed before budget counting, so wrapped
lines are safe.

## Checks at a glance

| # | Refuses |
|---|---|
| C0 | a broken spec (missing keys object, non-integer budgets, missing lists) |
| C1 | missing keys, invented keys, duplicate keys, empty values, unkeyed prose |
| C2 | any value over its max_chars |
| C3 | SARVESH / TODO / TBD / FIXME / lorem ipsum / "stand-in" anywhere in the file |
| C4 | any banned_phrases substring in a value |
| C5 | any digit-run not in allowed_numbers |
| C6 | emails, non-allowlisted URLs/domains, phone-like sequences in values |
