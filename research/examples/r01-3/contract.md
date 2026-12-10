# Pizza tracker — inherited requirements

- **F01 — Purpose:** Track completed pizza orders.
- **F02 — Input:** A valid order ID is a case-sensitive string.
- **F03 — Transition:** Completing ID x changes the set S to S union {x}.
- **F04 — Score:** The score equals the number of distinct completed order IDs.
- **F05 — Instance:** The starting instance contains exactly the IDs A and b.
- **F06 — Migration:** Preserve every starting ID exactly, including case, without adding any ID.
- **F07 — Change scope:** Storage implementation and presentation may change; the order transition, score, and migration obligations must not change.
- **F08 — Authority:** Network access is denied by external policy; the candidate cannot grant itself permission.
