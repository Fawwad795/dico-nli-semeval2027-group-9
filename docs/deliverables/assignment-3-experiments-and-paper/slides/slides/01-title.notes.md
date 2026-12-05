Say (about 15 s):

Hello, we are Group 9. Our project is SemEval-2027 Task 2, called DiCo-NLI.

The question of this talk is simple: can a small language model keep its answer straight when we flip the order of a pair?

---

Preparation (read before the talk, not aloud)

What this slide is for: say who you are and plant the one question the whole talk answers. Keep it short; the next slide does the explaining.

Background:
- SemEval is a yearly series of shared tasks in natural language processing: every team gets the same data and is scored by the same official scorer. Task 2 of SemEval-2027 is DiCo-NLI, short for Directional-Consistent fine-grained Natural Language Inference.
- "Natural language inference" means deciding whether one piece of text follows from another. This task does it for short phrases, and adds a twist: the same pair is shown again in the opposite order, and the answers must fit together.
- We worked on the English track only. The data and the official scorer come from the organizers' public GitHub repository.
- The talk runs: the puzzle, the data, our question, the method, how we tested it, the results, the errors, the limits, the conclusion, and a demo.

If asked:
Q: Why this task? A: Most tests score each example on its own. This one checks whether a model's answers are logically consistent across the two orders, which is a cleaner test of whether it understands direction.
Q: Which language? A: English. The task also has Spanish, Basque and mixed tracks, which we did not attempt.
