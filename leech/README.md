# The leech

Phillip's idea (19 Dec 2026): feed tiny's bank from a big model. A model's facts are spread across billions of numbers, so they can't be copied out. The only way to get them is to ask, so the leech quizzes the model and keeps only what holds up.

1. **Things.** For each topic, Gemma 4 12B lists the things two different ways. Only things on both lists are kept (one plain word each, so tiny can file them).
2. **Three ways.** Each fact is asked three different ways. Answers that disagree mean Gemma was guessing, so the fact is dropped and goes on the debunked shelf as a caught bluff. An "UNKNOWN" on any wording drops the fact quietly, because an honest "don't know" isn't a bluff.
3. **Cross-check.** Answers that agree are checked against Wikidata or PubChem where the topic has a source. A match is "cross-checked". A clash, where Gemma was sure but the source says otherwise, goes on the debunked shelf with the source's value. With no source, the card still comes, and the app gives it a red note.
4. **Never again.** The phone's debunked shelf (Lab → Debunked shelf → Export for leech) can be given to the notebook. Facts on it are skipped.
5. **Every run pulls new facts** (20 Dec). Gemma is frozen, so asking it the same way twice gives the same facts. Each run gets a new random seed: random topic order, Gemma's second list limited to 5 random starting letters, "leave out these, they're done", and up to half the things drawn at random from Wikidata (well-known ones, one-word names). Facts the bank, the pile or an earlier run already has are skipped. Each run writes `leech-done.txt`. On Kaggle, add the last run's output (Add data → Your Work) and/or the phone's **Export for leech** file (Add data → Upload), and the notebook finds them by itself. `SEED = -1` gives the old fixed run.
6. **Fill empty kinds** (20 Dec). The phone's Export for leech file also lists "wanted" kinds: kinds tiny has lessons for but no cards (page loads leave these, like capability, product, origin), with tiny's own wordings. `fill.py` asks Gemma what they're about, then runs each as a topic, asked 3 ways with tiny's wordings, before the other topics. Where the kind has a Wikidata property (origin, product, maker, material...) the answer is checked; a mismatch is a red note, never a clash. Cards are marked as drafts. In the notebook: `FILL_EMPTY = True`; `TOPICS = ""` runs only the fill.
7. **Practice wordings.** Gemma writes questions for each kind ("how dense is {t}"). The app keeps them for kinds tiny doesn't know yet, and lays them as lessons when the first card of that kind is OK'd.

The output is `leech.json`. On the phone: **Lab → Load facts → Load leech file**. Every card waits in the unchecked pile for an OK, spot-checked one topic at a time. Nothing is filed by the notebook.

## Files

- `topics.py`: the 26 topics (science, the world, building, everyday). Each one is a kind of card about a kind of thing, with three questions for Gemma and the source that can check it.
- `units.py`: reads numbers and units ("1,538 °C", "7.87 g/cm³") and turns them into the units the app files.
- `sources.py`: Wikidata (SPARQL) and PubChem (PUG REST) lookups, and `pool()`: random well-known things from Wikidata.
- `fill.py`: empty kinds from the phone's export -> topics (Gemma says what they ask about; tiny's wordings are the 3 ways to ask).
- `leech.py`: the quiz. `python leech.py OUT.json --topics all --things 60 [--debunked shelf.json] [--seed 0] [--known leech-done.txt export.json ...] [--fill]`.
- `test_leech.py`: offline tests with a pretend Gemma (`python leech/test_leech.py`).
- `verax_leech.ipynb`: the Kaggle notebook (GPU, Internet on).

## Rules

- Only Apache or MIT models are quizzed (Gemma 4 is Apache 2.0). Claude's words never train Verax: the questions in `topics.py` are prompts for Gemma, and only Gemma's answers (checked) and Gemma's own practice wordings reach tiny.
- Book text never goes in here or anywhere public.
- Every card waits for Phillip's OK on the phone.
