# Origin Shift

An independent evaluation companion to Deznabi, Kumar and Fiterau, *Resolution-Aware Retrieval Augmented Zero-Shot Forecasting* (arXiv 2510.16695v1). Inspect how changing temperature-unit origin can change percentage-error rankings without changing physical forecasts.

Website: https://harsh23kashyap.github.io/origin-shift/

Start with case 31. Fahrenheit MAPE favors A; Kelvin favors B, while normalized MAE/MSE and physical freeze decisions stay unchanged. Inspect exact roots and undefined poles, then export the case. The full 540-case authored census retains undefined Celsius comparisons. This is a metric diagnostic, not a trained forecasting reproduction or evidence of changed rankings in the paper's actual predictions.

## Reproduce

Python standard library only for the study and checker. The website needs no package installation. Run `python3 code/check.py` to independently validate saved results and reject four corruptions. Run `python3 code/run.py` to regenerate the sealed cohort. The protocol, inputs and seal are in `study/`.

Earlier pre-scoring protocol wording and its seal are retained, as is the original failed aggregate-baseline check. The current runner records that mismatch rather than requiring favorable agreement. Run `python3 build.py` to rebuild the hashed script and study copy from `src/app.js`. The browser uses BigInt rational arithmetic; chart positions and rounded numbers are display values.

Read `FINDINGS.md` for denominators, baseline failure, post-hoc reconciliation and limits; `QUALITY.md` for scoped interface checks and remaining manual work; and `SOURCES.md` for source coverage and availability. Original code and authored inputs are MIT licensed. No affiliation or endorsement by the authors or UMass Amherst is implied.
