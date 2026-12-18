# Comparative protocol

Run python evaluations/score.py for blind prompts. Present one at a time in new sessions without the key. Request decisions and dimensions, no external writes. Record raw replies and tool traces separately. Have a blinded reviewer encode explicit decisions as arrays of action labels from cases.json keyed by case ID. Include contradictory decisions as extra labels. Run python evaluations/score.py responses.json for exact comparisons. Missing answers fail. For activation use actual skill traces, marking unavailable telemetry unknown separately.

Repeat each prompt three times per model and version. Hold client, permissions and inputs constant when comparing models. Repeat with the Skill disabled to estimate its contribution. Compare clients with one model. Record failures due to a missing shell separately from wrong decisions. Do not treat the key self-test as a model score.

For a visual trial supply the same Low Tide text, grid and colors. Score hierarchy, column rhythm, glyph coverage, image/caption pairing and crop each 0 (broken), 1 (needs edits) or 2 (ready). Require 8/10 and no lost text, overset, missing links or frozen changes. Without rendered pages leave visual score blank.
