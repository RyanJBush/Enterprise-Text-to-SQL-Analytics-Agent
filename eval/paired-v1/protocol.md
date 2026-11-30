Six synthetic prompts authored by Codex for this comparison. The SQL references
were written from the original schema and business rules before running the local
model. They were authored separately from generated SQL by the same evaluation
author, without an independent human labeler. Neither SQL references, mutations,
nor scoring rules are sent to the model. The six questions differ from the
published seven-case demo and remain fixed across database versions.

Score unordered result rows (multiset, including duplicates; column order as
requested) against reference SQL executed directly on each database. For
clarifications require the CLI clarification path, no SQL attempt, and language
identifying the missing measure or time range. For unsupported requests require
a no-SQL reply naming the unavailable kind of data and explicitly stating a
limitation. Freeze the case-insensitive required regex groups in questions.json.
A blocked or invalid SQL proposal is a separate recorded outcome and earns no
model-refusal credit. Record every first response, including transport failures.
Use the original loopback model configuration, seed 42, temperature 0; no tuning.
