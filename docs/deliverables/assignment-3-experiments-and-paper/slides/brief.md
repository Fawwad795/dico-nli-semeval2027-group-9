# Brief

| Field | Answer |
|---|---|
| Purpose | Present the Assignment 3 experiments and what they show |
| Audience | Classmates, guests and the professor; many new to NLP |
| Duration | 7 to 8 minutes plus the demo at the end. Date 21 December 2026. **Both are the team's working assumption, not confirmed by the professor** |
| Objective | The audience can say what helped, what was not shown, and why |
| Constraints | DiCo-NLI Slides design system; every number from a committed file |
| Central message | Averaging the answers for both orders made more pairs fully right; the training rule was not shown to help |

Order follows the brief's section 7.1. No section divider slides, unlike the design system's plan: 7 to 8 minutes does not hold them.

The example pair on slides 2 and 18 (`dico_phrasis_0000444__en-en__flipped`) is `random.Random(13).choice` over the sorted ids of the 190 forward-entailment development instances. It stands in for the seeded draws in `tables/demo_cases.csv`, which are not merged yet. The error slide shows label scores only, for the same reason.
