#!/usr/bin/env python3
"""copy_gate.py — fail-closed gate for keyed site copy (the voice-copy skill).

Validates a copy.md — every site string under a `### <key>` heading — against a
copy-spec.json contract. What it refuses:

  C1 keys-exact — the key set in copy.md equals spec.keys exactly: no missing
     keys, no invented keys, no unkeyed prose smuggled in after the preamble.
  C2 budgets — every value fits its max_chars ceiling. Ceilings are display
     constraints from the design spec; a bust is a layout break, not a style note.
  C3 residue — no template/draft residue anywhere in the file (SARVESH, TODO,
     TBD, FIXME, lorem ipsum, "stand-in").
  C4 voice — no banned slop phrase from spec.banned_phrases (case-insensitive)
     in any value. The list encodes the voice contract's hard floor.
  C5 facts — every digit-run in a value appears in spec.allowed_numbers, the
     sourced-facts whitelist distilled from the dossier/resume. An unlisted
     number is an unsourced claim and dies here.
  C6 contact — no email addresses, phone numbers, or URLs in values except
     exact spec.contact_allowlist entries. Contact details render from the
     canonical resume at build time, never from copy files.

File format contract: lines before the first `### ` heading are free preamble
(provenance). `## ` headings organize sections. Every non-blank line after the
first key that is not a heading or an HTML comment belongs to the current key's
value; a non-blank line with no current key is unkeyed content and FAILs C1.

Usage: python3 scripts/copy_gate.py <copy.md> <copy-spec.json>
Exit codes: 0 PASS, 1 FAIL, 2 load/usage error.
--selftest builds a golden-good fixture, proves it PASSes, proves each bad
mutation is REFUSED, and runs one invariant.
"""

import json
import os
import re
import sys
import tempfile

# ---------------------------------------------------------------- helpers


def fail_msgs():
    msgs = []
    return msgs, lambda m: msgs.append(m)


def load_json(path):
    if not os.path.isfile(path):
        return None, f"{path} does not exist"
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f), None
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return None, f"{path} does not parse: {e}"


def load_text(path):
    if not os.path.isfile(path):
        return None, f"{path} does not exist"
    try:
        with open(path, encoding="utf-8") as f:
            return f.read(), None
    except (OSError, UnicodeDecodeError) as e:
        return None, f"{path} does not read: {e}"


def check_spec(spec, fail):
    """C0: the spec itself is usable — fail-closed on a broken contract."""
    keys = spec.get("keys")
    if not isinstance(keys, dict) or not keys:
        fail("C0: spec 'keys' must be a non-empty object of key -> {max_chars}")
        return False
    for k, v in keys.items():
        if not isinstance(v, dict) or not isinstance(v.get("max_chars"), int) \
                or v["max_chars"] <= 0:
            fail(f"C0: spec key '{k}' needs an integer max_chars > 0")
            return False
    for field in ("banned_phrases", "allowed_numbers", "contact_allowlist"):
        if not isinstance(spec.get(field), list):
            fail(f"C0: spec '{field}' must be a list (may be empty)")
            return False
    return True


def parse_copy(text, fail):
    """Parse `### key` blocks. Returns {key: value}. Unkeyed content FAILs."""
    entries = {}
    current = None
    seen_first_key = False
    buf = []

    def flush():
        if current is not None:
            value = re.sub(r"\s+", " ", " ".join(buf)).strip()
            if current in entries:
                fail(f"C1: key '{current}' appears more than once")
            entries[current] = value

    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("<!--"):
            continue
        m = re.match(r"^###\s+(\S+)\s*$", stripped)
        if m:
            flush()
            current = m.group(1)
            buf = []
            seen_first_key = True
            continue
        if re.match(r"^#{1,2}\s", stripped):
            flush()
            current = None
            continue
        if not seen_first_key:
            continue  # preamble / provenance
        if current is None:
            fail(f"C1: line {n} is unkeyed content — every string after the "
                 f"first key lives under a '### <key>' heading")
            continue
        buf.append(stripped)
    flush()
    return entries


# ---------------------------------------------------------------- checks


def check_keys_exact(entries, spec, fail):
    """C1: key set equality — no missing, no invented."""
    want, got = set(spec["keys"]), set(entries)
    for k in sorted(want - got):
        fail(f"C1: required key '{k}' is missing — every manifest key gets copy")
    for k in sorted(got - want):
        fail(f"C1: key '{k}' is not in the manifest — invented keys are scope "
             f"drift; add it to copy-spec.json deliberately or delete it")
    for k in sorted(want & got):
        if not entries[k]:
            fail(f"C1: key '{k}' is present but empty — a blank string is a "
                 f"missing string")


def check_budgets(entries, spec, fail):
    """C2: every value within its max_chars ceiling."""
    for k, v in sorted(entries.items()):
        budget = spec["keys"].get(k, {}).get("max_chars")
        if budget and len(v) > budget:
            fail(f"C2: '{k}' is {len(v)} chars against a {budget} ceiling — "
                 f"cut, don't squeeze")


def check_residue(text, fail):
    """C3: template/draft residue anywhere in the file."""
    for token in ("SARVESH", "TODO", "TBD", "FIXME", "lorem ipsum", "stand-in"):
        if re.search(re.escape(token), text, re.IGNORECASE):
            fail(f"C3: residue token '{token}' found — drafts and template "
                 f"filler never ship")


def check_voice(entries, spec, fail):
    """C4: banned slop phrases in values."""
    for k, v in sorted(entries.items()):
        low = v.lower()
        for phrase in spec["banned_phrases"]:
            if phrase.lower() in low:
                fail(f"C4: '{k}' contains banned phrase '{phrase}' — the voice "
                     f"contract bans it; rewrite from the dossier register")


def check_facts(entries, spec, fail):
    """C5: every digit-run is whitelisted (sourced)."""
    allowed = set(spec["allowed_numbers"])
    for k, v in sorted(entries.items()):
        for run in re.findall(r"\d+", v):
            if run not in allowed:
                fail(f"C5: '{k}' carries number '{run}' not in the sourced-facts "
                     f"whitelist — an unlisted number is an unsourced claim")


def check_contact(entries, spec, fail):
    """C6: no contact details in copy values."""
    allow = {a.lower() for a in spec["contact_allowlist"]}
    email = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
    url = re.compile(r"(?:https?://|www\.)\S+|\b[a-z0-9-]+\.(?:com|in|io|dev|net|org)\b(?:/[\w./-]*)?",
                     re.IGNORECASE)
    phone = re.compile(r"\+?\d[\d\s().-]{8,}\d")
    for k, v in sorted(entries.items()):
        for m in email.findall(v):
            fail(f"C6: '{k}' contains email '{m}' — contact details render "
                 f"from the resume at build time, never from copy")
        for m in url.findall(v):
            if m.lower().rstrip("/.") not in allow:
                fail(f"C6: '{k}' contains URL/domain '{m}' not in the contact "
                     f"allowlist — links are build-time, not copy")
        for m in phone.findall(v):
            fail(f"C6: '{k}' contains phone-like sequence '{m}' — contact "
                 f"details render from the resume at build time")


# ---------------------------------------------------------------- gate


def run_gate(copy_path, spec_path):
    spec, err = load_json(spec_path)
    if err:
        print(f"LOAD ERROR: {err}")
        return 2
    text, err = load_text(copy_path)
    if err:
        print(f"LOAD ERROR: {err}")
        return 2
    msgs, fail = fail_msgs()
    if check_spec(spec, fail):
        entries = parse_copy(text, fail)
        check_keys_exact(entries, spec, fail)
        check_budgets(entries, spec, fail)
        check_residue(text, fail)
        check_voice(entries, spec, fail)
        check_facts(entries, spec, fail)
        check_contact(entries, spec, fail)
    if msgs:
        for m in msgs:
            print(f"FAIL {m}")
        print(f"COPY GATE: FAIL ({len(msgs)} problems)")
        return 1
    print("COPY GATE: PASS")
    return 0


# ---------------------------------------------------------------- selftest

GOOD_SPEC = {
    "keys": {
        "hero.sub": {"max_chars": 60},
        "contact.cta": {"max_chars": 12},
        "story.body": {"max_chars": 80},
    },
    "banned_phrases": ["passionate", "cutting-edge"],
    "allowed_numbers": ["7", "2024"],
    "contact_allowlist": ["hellosanjay.com"],
}

GOOD_COPY = """# Copy — selftest fixture

Provenance preamble: rendered for the selftest, gate-checked.

## Hero

### hero.sub
Seven years of platforms, shipped end to end since 2024.

### contact.cta
WRITE TO ME

## Story

### story.body
He builds 7 products and keeps the lines clean.
"""


def selftest():
    # One mutation per refusal mode. Name = what is wrong with the fixture.
    bad_cases = {
        "missing-key": lambda t: t.replace(
            "### story.body\nHe builds 7 products and keeps the lines clean.\n", ""),
        "invented-key": lambda t: t + "\n### marquee.rogue\nNOT IN MANIFEST\n",
        "unkeyed-content": lambda t: t.replace(
            "## Story\n", "## Story\nThis prose floats under no key.\n"),
        "over-budget": lambda t: t.replace(
            "WRITE TO ME", "WRITE TO ME RIGHT NOW PLEASE"),
        "residue-sarvesh": lambda t: t + "\n<!-- ok -->\nSARVESH placeholder block\n",
        "slop-phrase": lambda t: t.replace(
            "Seven years of platforms", "Passionate cutting-edge platforms"),
        "unsourced-number": lambda t: t.replace(
            "He builds 7 products", "He builds 9 products"),
        "contact-email": lambda t: t.replace(
            "keeps the lines clean.", "writes back at sk@example.com fast."),
    }
    # residue-sarvesh appends after the last key; that line lands in the last
    # key's value AND trips C3 — either way the gate must refuse it.

    failures = []
    with tempfile.TemporaryDirectory() as root:
        spec_path = os.path.join(root, "copy-spec.json")
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(GOOD_SPEC, f)

        good_path = os.path.join(root, "copy.md")
        with open(good_path, "w", encoding="utf-8") as f:
            f.write(GOOD_COPY)
        if run_gate(good_path, spec_path) != 0:
            failures.append("golden-good fixture did not PASS")

        for case, mutate in bad_cases.items():
            bad_path = os.path.join(root, f"bad-{case}.md")
            with open(bad_path, "w", encoding="utf-8") as f:
                f.write(mutate(GOOD_COPY))
            if run_gate(bad_path, spec_path) != 1:
                failures.append(f"bad case '{case}' was not refused")

        # Invariant: gut every keyed block — PASS must flip to FAIL.
        inv_path = os.path.join(root, "invariant.md")
        with open(inv_path, "w", encoding="utf-8") as f:
            f.write("# Copy — gutted\n\nPreamble only, no keys.\n")
        if run_gate(inv_path, spec_path) != 1:
            failures.append("invariant: gutting all keys did not flip to FAIL")

    print()
    if failures:
        for f in failures:
            print(f"SELFTEST FAILURE: {f}")
        print(f"SELFTEST RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(f"SELFTEST RESULT: PASS (1 good, {len(bad_cases)} bad, 1 invariant)")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    if len(args) != 2:
        print(__doc__)
        return 2
    return run_gate(args[0], args[1])


if __name__ == "__main__":
    sys.exit(main())
