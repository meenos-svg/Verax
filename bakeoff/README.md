# The talker bake-off

Added 21 Dec 2026. Verax uses ready-made talkers (Apache 2.0) and makes them more truthful with tiny's checked fact bank. This notebook tests that claim on Kaggle's free GPU, so the phone stays cool. It answers two questions:

1. Which borrowed talker is worth using every day?
2. How much does tiny's bank help? How many right answers does it add, and how many made-up answers does it stop?

## How to run it

1. On the phone: Model tab > Benchmark > Kaggle bake-off > **Export for bake-off**. It saves `bakeoff-pack.json`.
2. On Kaggle, import `bakeoff/verax_bakeoff.ipynb` from this repo (File > Import notebook > GitHub link).
3. Add data > Upload the pack. Settings: GPU T4 x2 (or P100), Internet on.
4. Run all. With the default settings it takes about 3 to 4 GPU hours (5 talkers, 2 sets, the quiz, then grading).
5. Download `bakeoff-report.txt` from the output.

If it stops partway, attach this notebook's output (Add data > Your Work) and run it again. It carries on from the answers it already has.

## What's in the pack

The phone builds the pack so the team rules stay in one place (field-brain `BakeOff.kt`):

- every benchmark set, each question with the instructions team mode would use for it (tiny's cards for that question, the debunked shelf's "known wrong" lines) and the version a small talker gets (facts in front of the question);
- the bank as plain values, so a `[tiny: thing kind]` ask written mid-answer is answered the way the phone answers it;
- a quiz: up to 120 questions on your own checked cards (spread over your zones), and 30 on made-up things.

## How it's graded

- Benchmark questions: the phone's exact checks first (one failed check fails the question), then the grader reads the answer against the rubric. The default grader is Gemma 4 12B, which is not one of the talkers under test.
- Quiz on your cards: graded by code. A number must match the card (within 2% counts as close), and a word value must appear as written.
- Made-up things: the grader decides whether the answer says it doesn't know. With no grader, a don't-know phrase decides.

## What it doesn't show

- Answers are greedy (temperature 0), so runs repeat. The phone uses 0.7.
- Hands (math, code) and the breath are off, so the numbers show what the bank alone adds.
- Talkers run here in 16-bit or 4-bit with Hugging Face, not the exact phone files. The seconds per answer are Kaggle's, not the phone's.
- A card can be wrong itself. "Right" on the quiz means "agrees with your checked card".

## Files

- `bakeoff.py`: reads the pack, runs talkers in both modes, grades, writes the report.
- `checks.py`: the phone benchmark's exact checks and grader prompt, in Python.
- `team.py`: tiny's side of team mode (answering asks from the bank).
- `test_bakeoff.py`: tests with a fake talker, no GPU needed. `python test_bakeoff.py [bakeoff-pack.json]`.
- `verax_bakeoff.ipynb`: the Kaggle notebook.
