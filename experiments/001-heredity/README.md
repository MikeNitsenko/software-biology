# E001: initial fixture

Run `python experiments/001-heredity/run.py` from the repository root.

The hand-written original and rewrite both produce the score trace `[0, 1, 2, 2, 3, 3]`; the deliberately defective variant produces `[0, 1, 2, 3, 4, 5]` and is rejected. All three satisfy the nonnegative-score condition. See `fixture-results.json` for the captured output.

This is a deterministic sanity check of the evaluator, not evidence that explicit genomes improve LLM-assisted engineering. The genome is descriptive and is not used by this evaluator to derive assertions. See `PROTOCOL.md` for the proposed controlled study.

The [isolated evaluation harness](HARNESS.md) stages the three-arm design and checks frozen candidate submissions on a disposable Linux runner. Its public controls are exercised in CI.

The [run history](results/README.md) records the exploratory pilot and the evaluation replay of its saved candidates.
