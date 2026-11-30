# Storyboard

| # | Title | Speaker notes |
|---|---|---|
| 1 | Same words, flipped order | Say who we are and the one question of the talk. (20 s) |
| 2 | Flip the pair, flip the answer | The first phrase says more, so it entails the second. Reverse them and the label has to reverse too. The pair was drawn with seed 13 from the 190 forward pairs of dev. (30 s) |
| 3 | Every pair gets one of four answers | Name the four labels once. Reversing keeps the first, swaps the middle two; for the last we assume it stays. (25 s) |
| 4 | The longer phrase often says more | A model can lean on length alone, which is a shortcut. (25 s) |
| 5 | Being consistent is easy to fake | This introduces the three official scores. SoftCons alone rewards a constant answer, so we always show it with the other two. (35 s) |
| 6 | Does the flip rule help? | The research question: can a small adapted decoder reach the encoder, and does enforcing reversal improve correctness? (25 s) |
| 7 | Ask twice, then average | In training, a consistency loss pulls the aligned answers together (strength lambda). At prediction, we average them: symmetrized decoding. (35 s) |
| 8 | One small decoder, two reads | Qwen2.5-1.5B stays frozen; LoRA adapters are trained. Do not walk through every box. (25 s) |
| 9 | Four systems, one fixed rule | DeBERTa is the encoder baseline. Lambda was chosen on validation data only. A difference is shown only if all three seeds agree. (30 s) |
| 10 | Ours and the encoder: no clear winner | Training closes the gap to the encoder. Our mean is higher, but under our rule we cannot tell the two apart. Do not say we beat it. (35 s) |
| 11 | The exact scores | For reference; spend little time here. Means and standard deviations over three seeds; zero-shot is one run. (25 s) |
| 12 | Averaging gets more pairs fully right | The clearest finding, and it needs no extra training. It also holds on the encoder with a smaller gain. Weighted F1 also rises but that is not shown. (35 s) |
| 13 | Flip training: no gain shown | Our own hypothesis H6 failed its criterion: SoftCons was not shown higher. Not shown means we cannot tell them apart, never no effect. (30 s) |
| 14 | Negative pairs are hardest | Errors concentrate in the negative label. A negative answer on a reversible pair always counts as inconsistent. The category analysis is not in this deck yet. (30 s) |
| 15 | Our evidence is small | There are 277 reversible pairs. Lambda 2 is the edge of the grid. (30 s) |
| 16 | Next: a separate test set | The official test set is released on 10 January 2027. Class weighting targets the negative label. (20 s) |
| 17 | Reading twice is what helped | What we learned: the decoding step helped, the training rule was not shown to. Why it matters: it works on systems already trained. (25 s) |
| 18 | Watch it read both ways | Switch to the live script; this slide is the fallback. It runs a saved checkpoint, seed 13; the scores on other slides are three-seed means. (60 s) |
