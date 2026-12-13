# Project memory — pointer, not a status page

This file exists so an agent that has lost the thread gets oriented in one glance. It is
**not** state. The newest dated entry in `mem-entries.md`, plus a live check, wins over
anything written here or in chat history.

## Read in this order

1. `tools/session-brief.sh` — one screen of live context and warnings.
2. `STATUS.md` — the only live state page; act only on its `## Next action`.
3. `BENCH-FACTS.md` — physical invariants: UART is read-only, the bench link, recovery,
   flash slots.
4. `RUNBOOK.md` and `LESSONS.md` — procedure and past mistakes, before any device action.
5. `EVIDENCE-INDEX.md` — claims with receipts.

`WHERE-WE-ARE.md` is the plain-language one-screen summary when a session feels lost.

## Where each truth lives

| Question | File |
|---|---|
| What is true right now, what do I do next | `STATUS.md` |
| Physical rules of the bench and the box | `BENCH-FACTS.md` |
| How to run a device step safely | `RUNBOOK.md` |
| Every decision and why | `DECISIONS.md` |
| Mistakes already paid for | `LESSONS.md` |
| Full history, newest dated entry wins | `mem-entries.md` (index: `mem-entries-INDEX.md`) |
| Which claim has which receipt | `EVIDENCE-INDEX.md` |
| Session handoff | `SESSION-HANDOVER.md`, `HANDOFF-DSH.md` |

## Standing rules

- Never act on a state claim from this file, chat history, `README.md`,
  `CURRENT-TRUTHS.md`, `PLAN-FULL-REVERSAL.md`, or `docs/archive/`. The ledger and a live
  check are the authority.
- If a live document contradicts `STATUS.md`, fix the document.
- Before any hardware action: `BENCH-FACTS.md` then `RUNBOOK.md`. UART is read-only.
- Record every decision, negative result, and pinned artifact as its own dated entry; a
  negative result is a result and gets recorded the same way as a win.

## About this file

Maintained by the `remember` skill. Keep it under ~150 lines and keep it a pointer: if a
fact could go stale, link to the page that owns it instead of restating it here.
