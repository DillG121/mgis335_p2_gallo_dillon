Model Card

Decision and user: A defensive coordinator chooses a play call before every snap (about 60 times per game). The model estimates the likelihood of the offense calling a pass play and recommends a pass-oriented or run-oriented defensive look.

Unit of prediction: One row per scrimmage play (pass or run plays).

Target: 'is_pass' = 1 if the QB dropped back (pass attempts, sacks, or scrambles). 'is_pass'= 0 for designed runs. 
This excludes kickoffs, punts, field goals, kneels, spikes, plays nullified by penalty, extra points, and 2-point conversions (no down).

Data: nflverse/nflfastR play-by-play, 2026 regular season weeks 1–13, 33,450 raw rows → 23,433 scrimmage plays (Real Data).

Features: Down, yards to go, yards from opponent end zone, score differential, quarter, game seconds left, half seconds left, offense timeouts, defense timeouts, offense's pregame spread, pregame total. All are known at prediction time.

Excluded on purpose: 'shotgun', 'no_huddle' (visible only as the offense lines up after a play would be called). Play descriptions, yards gained, EPA, win probability, and any result column (these happen after the snap). Player and coach names (not important to what we are doing).

Split: By week: weeks 1–9 train (16,671 plays), weeks 10-11 tuning and threshold check (3,297 plays), weeks 12-13 test (3,481 plays). Time split because the model is used on games and random splits would mix plays from the same drives.

Baseline: Best simple rule on training weeks under the same costs: pass if down ≥ 1 and yards to go ≥ 2, otherwise run. Test: accuracy 60.8%, (cost 40.8 per 100 plays). Always guessing pass: 58.4%, cost 41.6.

Model: Model: Random forest (300 trees, minimum 20 plays per leaf, each split considers half of the features), tuned on weeks 10–11, where it had the best validation log loss (0.5354, vs. 0.5643 for the decision tree and 0.5865 for logistic regression). 
Test (weeks 12–13, 3,481 plays): AUC 0.786, accuracy 64.9%, cost 38.2 per 100 plays, i.e. 2.7 units (about 6.5%) better than the baseline's 40.9.

Threshold and cost: Cost of a missed pass (said run, was pass) = 2. cost of a missed run = 1. I chose this because passes are more likely to produce explosive plays (20+ yard plays) than runs in the training weeks. Therefore, calling a run when it's a pass play is more likely to cost more. Threshold = 1 / (1 + 2) = 0.33. Confirmed on tuning weeks: cost was lowest from 0.30 to 0.45 (37.0 to 37.9 per 100) and jumped to 42.5 at 0.50. These costs are my assumption, not measured.

Where it is weakest: 1st down: accuracy 53.8% (cost 48.8 per 100 plays), since offenses have the most freedom to do whatever on 1st down.

Do not use it for: Scouting a specific team's tendencies. This model does not base decisions on how certain teams like to play.

What would change the recommendation: If the true cost of a missed pass is different from what I estimated, the cutoff would also change and therefore it would call pass looks more/less often. 