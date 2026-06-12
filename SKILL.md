---
name: voice-copy
description: Use when a project needs its site or product copy written as a gated, keyed deliverable from real source material — trigger phrases like "write the site copy", "fill the copy keys", "produce copy.md from design.md", "rewrite this page in the site owner's voice from the resume"; file states like a design spec whose text slots hold placeholder stand-ins, or a persona dossier that must be the only source of claims. Also use when existing keyed copy must be audited against budgets, voice, or claim sourcing. Do not use for long-form articles, blog posts, READMEs, or documentation prose with no key manifest — that is general writing, not a keyed copy contract.
---

# voice-copy

## Overview

Writes complete site copy as a machine-checkable deliverable: a `copy.md` whose
every string sits under a `### <key>` heading, matched one-to-one against a
`copy-spec.json` contract (key set, per-key length budgets, a sourced-facts
whitelist, a banned slop lexicon, a contact allowlist) distilled from the
project's design spec and persona dossier. The engine, `scripts/copy_gate.py`,
validates the result fail-closed; the voice itself is written from the source
material's verbatim bank, never defaulted.
The documented baseline failure this skill exists to prevent: an unaided agent,
given the dossier and the section list, invented project dates ("2020–2022"), a
job title ("TECHNICAL LEAD"), a LinkedIn URL, and a usage metric ("thousands of
creators"); busted at least five length budgets (one panel ~330 chars against a
220 ceiling); invented keys (`marquee.strip1/2`) while omitting all
case-study build keys; hard-coded contact URLs into copy; shipped the design
spec's placeholder stand-ins verbatim as "final" copy; and declared the
deliverable complete with zero verification.

## When to use

```dot
digraph when {
  entry [shape=doublecircle label="Start"];
  q1 [shape=diamond label="Is the deliverable keyed copy\n(site strings, CTAs, microcopy)\nrather than long-form prose?"];
  q2 [shape=diamond label="Do real sources exist —\na design spec with copy slots\nand a dossier/resume for facts?"];
  use [shape=box label="Use voice-copy"];
  no [shape=box label="Not this skill"];
  back [shape=box label="Produce the design spec /\ndossier first, then return"];
  exit [shape=doublecircle label="Proceed"];
  entry -> q1;
  q1 -> q2 [label="yes"];
  q1 -> no [label="no"];
  q2 -> use [label="yes"];
  q2 -> back [label="no"];
  use -> exit; back -> exit;
}
```

## IRON LAWS

```
1. EVERY CLAIM TRACES OR IT DIES — every fact in copy (number, date, title,
   metric, skill, availability status) traces to the dossier, resume, or
   declared source manifest. A plausible guess is a fabrication: the baseline
   invented project dates, a job title, and a profile URL inside one sitting.
   One fabricated line poisons every true one — hiring managers check.

2. THE MANIFEST IS THE DELIVERABLE — copy.md contains exactly the key set in
   copy-spec.json: no invented keys, no omissions, no unkeyed strings smuggled
   between headings. Placeholder strings in the design spec are structural
   stand-ins to REPLACE; shipping one verbatim means no copywriting happened
   on that key.

3. BUDGETS ARE LAYOUT LAW — every length ceiling comes from the design spec's
   boards; a bust is a broken panel, not a style preference. Cut the sentence,
   never argue with the number, never "let the layout cope".

4. CONTACT DETAILS NEVER ENTER COPY — emails, profile URLs, and phone numbers
   render from the canonical source (the resume) at build time. Copy carries
   labels, never addresses; the baseline fabricated a LinkedIn URL precisely
   because it tried to inline what it did not have.

5. THE VOICE IS WRITTEN, NOT DEFAULTED — a voice contract is written from the
   source material's verbatim bank before drafting, and the banned lexicon is
   enforced by the gate. Sourced lines are raw material to reimagine in the
   target register, not paste twice and call done.

6. THE GATE DECIDES DONE — the deliverable is complete when copy_gate.py
   prints COPY GATE: PASS and the literal output is pasted as evidence.
   "It reads done" shipped six failure classes in the baseline.
```

Violating the letter of these laws is violating the spirit. "The dates are a
reasonable guess for that era" or "it's only 20 characters over the ceiling"
is a violation.

## The loop

```dot
digraph loop {
  s0 [shape=doublecircle label="Intake"];
  s1 [shape=box label="1 Distill copy-spec.json\n(keys, budgets, whitelist,\nbanned lexicon, allowlist)"];
  s2 [shape=box label="2 Voice contract from the\nverbatim bank"];
  s3 [shape=box label="3 Draft copy.md, section by\nsection, claims checked at\nwrite time"];
  s4 [shape=diamond label="copy_gate.py PASS?"];
  s5 [shape=box label="5 Skeptic pass — re-source\nevery claim"];
  s6 [shape=doublecircle label="Handoff for human review"];
  s0 -> s1 -> s2 -> s3 -> s4;
  s4 -> s3 [label="fix, re-run"];
  s4 -> s5 [label="yes"];
  s5 -> s3 [label="claim dies,\nrewrite"];
  s5 -> s6 [label="clean"];
}
```

## Mandatory checklist

Announce: **"Using voice-copy to write the keyed copy for [project]."** Create a
TodoWrite item for EACH stage and complete them in order. Do not advance until
the current stage is done.

```
0. Intake — locate the design spec (copy keys + length budgets), the persona
   dossier / source manifest, and the canonical fact record (e.g. resume).
   REFUSE to run without sources: no dossier means every claim would be
   invented.

1. Spec — distill copy-spec.json: every manifest key with its max_chars
   (cite the design-spec board it came from; mark derived budgets), the
   allowed_numbers whitelist (every entry traces to a source), the
   banned_phrases lexicon, the contact_allowlist. This file is the contract
   the engine enforces.

2. Voice contract — write the register in 3-6 rules drawn from the source
   material's verbatim bank (quote the real lines). List which sourced lines
   are raw material to reimagine and which placeholder stand-ins must be
   replaced.

3. Draft — write copy.md section by section under `### <key>` headings.
   Check every factual token against the source AS YOU WRITE it; a claim you
   cannot point to dies in draft, not in review.

4. Gate — python3 scripts/copy_gate.py <copy.md> <copy-spec.json>. Paste the
   literal output. Fix and re-run until COPY GATE: PASS.

5. Skeptic pass — re-read every value asking "where exactly is this in the
   source?" and "would this embarrass the subject in an interview?". Kill or
   re-source anything unanswered, then re-run stage 4.

6. Handoff — deliver copy.md + copy-spec.json with the PASS line, key count,
   and the list of derived budgets. STOP for human review — copy is approved
   by its owner, never self-approved.
```

## Quick reference

| Check | Rule |
|---|---|
| C1 keys-exact | copy.md key set == spec.keys exactly; no empty values; no unkeyed prose after the first key |
| C2 budgets | len(value) <= max_chars for every key |
| C3 residue | no SARVESH / TODO / TBD / FIXME / lorem ipsum / "stand-in" anywhere in the file |
| C4 voice | no spec.banned_phrases substring (case-insensitive) in any value |
| C5 facts | every digit-run in every value appears in spec.allowed_numbers |
| C6 contact | no emails, URLs (outside contact_allowlist), or phone numbers in values |

`python3 scripts/copy_gate.py <copy.md> <copy-spec.json>` — exit 0 PASS, 1 FAIL, 2 load error.
`--selftest` proves the engine refuses duds.

## Common rationalizations — STOP

| Excuse | Reality |
|---|---|
| "2020–2022 is a reasonable guess for that project's dates." | A guessed date is a fabricated date — the baseline did exactly this. Trace it or drop the field to a sourced era range (IRON LAW 1). |
| "The design placeholder is already good copy, keep it." | Stand-ins are structure, not copy; the design spec says so itself. Shipping one means that key was never written (IRON LAW 2). |
| "It's only 20 chars over; the layout will cope." | Ceilings are layout law from the design boards — the gate refuses the bust either way (IRON LAW 3). |
| "Hard-coding the GitHub link makes the section work today." | The baseline inlined one real URL and fabricated a second. Labels in copy, addresses from the canonical source at build time (IRON LAW 4). |
| "I'll fill all the keys first and polish the voice later." | Defaulted voice ships slop — 'force multiplier', 'production-grade' twice. Contract first, then draft (IRON LAW 5). |
| "The copy reads done; the gate is a formality." | The baseline 'read done' and carried six failure classes. PASS pasted or it is not done (IRON LAW 6). |
| "More keys = more content; I'll add a marquee and a testimonial." | Unrequested keys are scope drift the build cannot consume; testimonials without a sourced quote are fabrications (IRON LAWS 1, 2). |

## Red flags — you are rationalizing, start over

- You are drafting copy and copy-spec.json does not exist yet -> stage 1.
- A number, date, title, or metric in your draft that you cannot point to in the source -> stage 3 (kill or re-source it).
- Any value containing "@", "http", "www.", or a bare domain not in the allowlist -> stage 3.
- A design-spec placeholder string appearing verbatim in copy.md as a final value -> stage 3.
- You are about to report completion without pasting the literal COPY GATE: PASS -> stage 4.
- The skeptic pass found nothing at all -> rerun it on the five highest-stakes claims; an audit with zero findings on first copy is usually a skipped audit -> stage 5.

## Reference files

- `scripts/copy_gate.py` — the fail-closed engine (`--selftest` included).
- `references/copy-spec-schema.md` — the copy-spec.json schema and how to distill budgets, the facts whitelist, and the banned lexicon from a design spec + dossier.
- `evals/evals.json` — RED-GREEN behavioral evals (baseline failures this skill corrects).
