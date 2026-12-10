Verification log

Two traced numbers 

1. Test Size and Pass Rate: Test set: 3,481 plays, pass rate 57.5%. Re-filtered the raw '.xlsb' to weeks ≥ 12, 'play_type' in {pass, run}, counted 'qb_dropback == 1'. The numbers matched

2. Baseline cost: 40.85 per 100 plays. Counted FN = 59 and FP = 1,327 directly from the raw rows (2 × 59 + 1,327) / 3,540 × 100. 40.85

Leakage check
Most suspicious feature: 'posteam_spread' (with 'total_line'). It is game-level, so a model could use it and recognize a specific game or rather than the situation. I refit without both:

	      | AUC | Log loss | Accuracy | Cost / 100 |

With spread and total: 0.7715 | 0.5576 | 64.9% | 37.82 |
Without: 0.7731 | 0.5574 | 65.0% | 37.71 |

Interpretation: Nothing changed, and the score went up very slightly. The absence of a drop says the model was not leaning on them, not that they are proven safe. They don't seem to matter too much to the predictions so I just chose to keep them anyway.
