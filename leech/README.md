# The leech

Phillip's idea (19 Dec 2026): feed tiny's bank from a big model. A model's facts are spread across billions of numbers, so they can't be copied out. The only way to get them is to ask, so the leech quizzes the model and keeps only what holds up.

1. **Things.** For each topic, Gemma 4 12B lists the things two different ways. Only things on both lists are kept (one plain word each, so tiny can file them).
2. **Three ways.** Each fact is asked three different ways. Answers that disagree mean Gemma was guessing, so the fact is dropped and goes on the debunked shelf as a caught bluff. An "UNKNOWN" on any wording drops the fact quietly, because an honest "don't know" isn't a bluff.
3. **Cross-check.** Answers that agree are checked against Wikidata or PubChem where the topic has a source. A match is "cross-checked". A clash, where Gemma was sure but the source says otherwise, goes on the debunked shelf with the source's value. With no source, the card still comes, and the app gives it a red note.
4. **Never again.** The phone's debunked shelf (Lab, Export shelf) can be given to the notebook. Facts on it are skipped.
5. **Practice wordings.** Gemma writes questions for each kind ("how dense is {t}"). The app keeps them for kinds tiny doesn't know yet, and lays them as lessons when the first card of that kind is OK'd.

The output is `leech.json`. On the phone: **Lab → Load facts → Load leech file**. Every card waits in the unchecked pile for an OK, spot-checked one topic at a time. Nothing is filed by the notebook.

## Files

- `topics.py`: the 26 topics (science, the world, building, everyday). Each one is a kind of card about a kind of thing, with three questions for Gemma and the source that can check it.
- `units.py`: reads numbers and units ("1,538 °C", "7.87 g/cm³") and turns them into the units the app files.
- `sources.py`: Wikidata (SPARQL) and PubChem (PUG REST) lookups.
- `leech.py`: the quiz. `python leech.py OUT.json --topics all --things 60 [--debunked shelf.json]`.
- `test_leech.py`: offline tests with a pretend Gemma (`python leech/test_leech.py`).
- `verax_leech.ipynb`: the Kaggle notebook (GPU, Internet on).

## Rules

- Only Apache or MIT models are quizzed (Gemma 4 is Apache 2.0). Claude's words never train Verax: the questions in `topics.py` are prompts for Gemma, and only Gemma's answers (checked) and Gemma's own practice wordings reach tiny.
- Book text never goes in here or anywhere public.
- Every card waits for Phillip's OK on the phone.
