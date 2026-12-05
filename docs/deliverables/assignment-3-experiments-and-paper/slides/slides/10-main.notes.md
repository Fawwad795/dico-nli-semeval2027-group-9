Say (about 25 s):

First result. Untrained, the decoder scores 0.267 weighted F1. Training recovers that gap: with averaging, our model reaches 0.839, against 0.807 for DeBERTa.

[pause]

Our mean is higher, but two of the three seeds cannot separate the two systems. So under our rule the difference is not shown, and we do not claim to beat the encoder.

---

Preparation (read before the talk, not aloud)

What this slide is for: the headline comparison with the encoder, stated honestly.

Background:
- Bars are weighted F1 on the development set: untrained decoder 0.267 (one run), DeBERTa one read 0.807 (plus or minus 0.015 over seeds), ours averaged 0.839 (plus or minus 0.012).
- Training is the big effect: plain LoRA training (lambda 0) recovers essentially all of the gap between the untrained decoder and the encoder: 0.997, 1.031 and 1.027 of it on the three seeds.
- Ours minus DeBERTa: +0.032 weighted F1, but on two of the three seeds the interval includes zero, so it is not shown. On HardCons ours is +0.060 and non-inferior: at least level with the encoder, not shown better.
- So we do not claim to beat the encoder. The honest summary is: a small decoder, adapted cheaply, reaches the encoder's level.

If asked:
Q: Is it fair to compare averaged ours with single-read DeBERTa? A: DeBERTa saved its probabilities in one order only, so full averaging was impossible. A restricted averaged form for DeBERTa (twin-only) scores 0.804 weighted F1 and 0.833 HardCons, so the picture does not change.
Q: So which model is better? A: On these data we cannot separate them on weighted F1. On HardCons ours is at least level.
