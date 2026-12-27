# Controlled experiment protocol

## Research question
Does adding CampusIQ retrieval context improve answer grounding and source attribution compared with asking the same local model without retrieved context?

## Conditions
- Control: same Qwen2.5-1.5B model, same question, no retrieved university-document context.
- Treatment: same model and question, with top-k retrieved chunks and source/page identifiers.
- Keep model version, prompt settings, question set, and decoding parameters fixed.

## Measurements
For each question record correctness against a human-verified answer key, citation precision, citation page accuracy, abstention correctness, latency, and failure notes. Report aggregate counts and denominators; do not infer improvement from a tiny or incomplete sample.

## Procedure
1. Freeze a 25-question set with answerable and unanswerable items.
2. Establish expected answer, supporting source and page for answerable items.
3. Run both conditions on the same questions.
4. Blindly review outputs against the answer key.
5. Report paired outcomes, errors, and limitations.

No results are claimed until the experiment is actually run.
