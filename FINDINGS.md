# Origin Shift: bounded findings

Twenty of 540 authored two-observation forecast pairs have opposite strict MAPE orders in Fahrenheit and Kelvin. The same physical forecasts keep identical scale-normalized MAE/MSE and unit-correct freeze-event decisions. This finite cohort demonstrates unit-origin sensitivity. It does not estimate its prevalence in weather data or establish a new forecasting method. The paper's actual predictions are unavailable to this study, so no change in its model ranking is claimed.

The cohort combines fifteen increasing target pairs from six Celsius temperatures with nine signed error profiles and 36 unordered profile pairs. Celsius MAPE is undefined in 180 cases; those cases remain in the census. On 360 valid cases, Celsius–Fahrenheit has 21 strict reversals, 12 comparisons tied in either unit and 327 with the same strict order. Celsius–Kelvin has 18, 12 and 330 respectively. Fahrenheit–Kelvin uses all 540 cases: 20 reversals, no ties and 520 with the same strict order. No epsilon or row dropping is introduced.

The extension certifies the entire zero-origin domain [0, 273.15] in Celsius increments. After splitting at poles, clearing positive denominators gives an affine numerator for each two-observation MAPE difference. Exact roots certify open sign intervals and defined tie points. Sixty-three cases permit both strict orders somewhere in this domain; 63 have an interior root; 432 have at least one pole. These counts are distinct from the 20 primary Fahrenheit–Kelvin reversals.

Case 31 has truths (−10, −5) °C, forecast A (−8, −9) and forecast B (−6, −6). Fahrenheit MAPE favors A (4590/161% versus 4770/161%), whereas Kelvin MAPE favors B (31778000/28225469% versus 26715000/28225469%). A's normalized MAE/MSE are 3 and 10; B's are 2.5 and 8.5. Both have two true-positive freezes in every correctly converted unit. Origins 8 and 20 are exact ties; origins 5 and 10 are undefined. The interface exposes these transitions and exports their certificates.

## Failed baseline and reconciliation

The predeclared aggregate baseline expected Table 4 to reproduce the abstract's rounded 71%/34% MSE improvements. The first runner failed that assertion before writing results. Table 4 gives 70.69% against HRRR (36.91 → 10.82), rounding to 71, and 35.21% against Chronos (16.70 → 10.82), rounding to 35. We retain the failed expectation and traceback. No cohort or endpoint changed; the runner now records the mismatch instead of requiring favorable agreement.

A separately labeled post-hoc reconciliation computes 34.09% from Table 2's Chronos-base 26.99 → full-model 17.79, at 48 hours rather than Table 4's 24 hours. This could explain the headline; we do not substitute that denominator into the primary baseline or call this a paper error. Table 2 also shows better MSE but worse MAE for the full model compared with retrieval alone.

A redundant signed-denominator explanation in the protocol was corrected before implementation and scoring; its original version and seal are preserved. The operative positive-denominator expression, inputs and endpoints remained fixed. The paper's stated January 2020–January 2023 data span and December 2023 figure dates remain an unresolved discrepancy; we do not infer leakage.

## Evidence and limits

An independent checker derives roots using signed rational denominators. It checks 1,620 unit rows, 900 affine regions, 2,952 interior sign probes, 3,240 normalized absolute-metric controls, 3,240 event controls, 1,620 scaling controls, 1,620 swapping controls and 135 duplicate-profile controls. Four corruptions are rejected. Same-environment replay is byte-identical. The actual browser rational helper matches 12,192 forecast records across 6,096 case/origin/scale settings, including named units, exact roots, poles and cell midpoints.

No model, ERA5/HRRR dataset, upstream program, GPU or LLM was executed. This is an aggregate arithmetic baseline and authored metric robustness experiment, not a reproduction of the trained retrieval architecture. A focused search did not locate matching code or raw forecasts in the inspected paper, lab links or first author's public account; it cannot prove absence elsewhere. The exact two-observation formula does not establish arbitrary-length results. Statistical confidence intervals are not appropriate for this exhaustive authored cohort.
