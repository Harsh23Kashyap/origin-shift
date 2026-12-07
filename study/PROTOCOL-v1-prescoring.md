# Origin Shift — prospective protocol

Sealed before scoring. This is an authored evaluation companion to Deznabi, Kumar and Fiterau (arXiv2510.16695v1), not a trained forecasting reproduction. The paper reports temperature metrics in Fahrenheit, including MAPE. Its authors explicitly distinguish average errors from freeze-event performance. The source predictions/code were not located in a focused paper/lab/first-author-public-repository search. Nothing here infers that the authors' model rankings change under conversion.

## Baseline and question

Baseline: recompute Table4's two relative MSE reductions (Informer+Ret10.82 vs HRRR36.91 and Chronos16.70), verifying rounding to the abstract's71% and34%. Preserve Table2's fullDec+Ret versusRet tradeoff:17.79vs17.95MSE but3.15vs3.11MAE. These are arithmetic checks on printed aggregates, not new model measurements.

Question: can the same physical forecasts have opposite MAPE rankings in Fahrenheit and Kelvin, while MAE/MSE and freeze decisions are invariant after correct conversion? Primary endpoint: number of strict Fahrenheit-versus-Kelvin MAPE order reversals among all540 fixed two-observation forecast pairs. Null ties remain separate. No statistical sample, seeds or confidence interval: this is an exhaustive authored finite cohort.

## Frozen cohort

Choose each distinct increasing pair from target Celsius temperatures[-10,-5,0,5,10,20] (15pairs). Nine forecast profiles (a,b) in[1,2,4]² predict(y1+a,y2−b), in Celsius. Compare each unordered pair of distinct profiles (36pairs per targetpair), ordered lexicographically:540cases. Both forecasts see identical targets; no training or data-fitting. Error directions are fixed, not selected on outcomes. This domain is illustrative and does not estimate prevalence in weather data.

Units: Celsius(zero offset0,scale1), Fahrenheit(offset160/9,scale9/5), Kelvin(offset5463/20,scale1), where displayedvalue=scale×(Celsiusvalue+offset). MAPE=100×mean(abs(pred−truth)/abs(truth)); undefined if any true value is exactlyzero. Never delete the zero row, insert epsilon or assign0/1. Celsius-undefined cases remain in the census. All Fahrenheit/Kelvin truths in this cohort are nonzero. MAE/MSE are reported with physical units and also normalized by scale/scale². Freeze means temperature<0C, correctly mapped to32F/273.15K; exact equality is not freeze. F1 is null when2TP+FP+FN=0, not automaticallyperfect. Report confusion counts as well.

## Substantive extension: exact origin intervals

For every pair, certify the entire MAPE order over the origin offset interval[0,5463/20]. Split at poles−y1 and−y2 in-domain, where either MAPE is undefined. On each open sign region, let d_i be absolute errorA−absolute errorB and s_i=sign(y_i+offset). The sign of MAPE_A−MAPE_B equals sign(d1*s2*(y2+offset)+d2*s1*(y1+offset)) multiplied by sign((y1+offset)*(y2+offset)). Equivalently use positive-denominator numerator d1*abs(y2+offset)+d2*abs(y1+offset). Save each affine segment's coefficients, exact interior root if any, sign cells and pole/endpoint states. Identicallyzero regions are ties throughout. No numerical root tolerance. This certifies the declared two-observation model, not arbitrary-length forecasts.

## Controls and checks

For every case/unit verify normalizedMAE/MSE match Celsius exactly; unit-correct confusion counts and F1 match; multiplying all values/errors/offset by positive factor7 preservesMAPE; swapping forecasts reverses comparison; duplicate-profile null controls9×15 preserveties whereverdefined. Report primary results plus Celsius/Fahrenheit/Kelvin pairwise valid denominators separately. Report count with an interior strict reversal somewhere in origin domain (requires both strict signs), distinct from primaryF/K reversals; roots/touches/poles distinguished.

Runner exact Fraction arithmetic, direct two-observation losses and affine segments. Independently written checker computes losses from explicit transformed predictions and validates origin segmentation via a distinct rational-function equation plus endpoint/interior probes, exact root set and signs. Reject changedunitvalue, missingcase, changedroot/interval, alteredsummary. Replay same environment; SHA raw output and preserve failures. The browser implements chosen-case rational calculations independently and must match saved cases and sealed origin probes.

## Budget and interpretation

One primary cohort, no tuning on results, no other datasets/model/API/GPU. Python standard library. At most540cases×3units and exactpiecewise certificates plus controls, bounded to a minute locally. If primary endpoint iszero, retain it; report interval results separately without retargeting. If nonzero, it demonstrates unit-origin sensitivity in these authored forecasts only. Same-scale absolute metrics and physical event decisions should be invariant. A metric dashboard can expose this choice; it cannot recover unavailable source forecasts or choose an empirically best model from aggregates.
