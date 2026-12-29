# My ideas and their research names

**Author:** meenos-svg (https://github.com/meenos-svg)
**Started:** 19 December 2026. **Last updated:** 29 December 2026 (Crescen: a crew brain, its way of adding a skill, dreaming, and the sealed fact box; fact cards that say when they are true; rules I change by talking, and a blueprint from the plan; the scratchpad, where Verax works a problem in a file before answering; Verax as a fact service for JobSite Quote; the searcher, which finds cards by meaning; the talker bake-off, and shelving my own talker; the doubt checker's rules; 20 Dec: filling empty kinds through the leech, random leech runs that skip what's known, and the wrong-thing rule for the judge; earlier, 19 Dec: lighter learning: stop when learned, the matrix-unit and 8-bit engine, an NPU stopwatch, the no-backprop tests, and the packer test; the Gemma leech, the debunked shelf, and engulf a page).
**Kept up to date:** a new row is added each time a new idea gets built.

I have no machine-learning background. I built Verax by working things out in my own pictures (cells, eyes, hands, shelves, a heart) and testing each idea at tiny size on my phone. Many of those ideas turned out to already have names in AI research. This page is the running record: what I called each idea, when I built it, what it does, what researchers call it, and the key paper.

Every date can be checked. The public code and its history are in this repo. The phone app is a private repo, so for app work I give the pull request (PR) number and its merge date. The code was written with Claude (Anthropic) as an AI coding assistant. The ideas, the design, the names and the decisions about what to test and keep are mine (see `NOTICE` and `docs/verax-design.md`).

## How to read the "found it on my own" column

- **Yes**: I came to the idea from my own reasoning and built it *before* I knew it had a research name. The name came later, from the glossary (16 Dec) or the prior-art search (19 Dec).
- **Partly**: the goal was mine, but the method was worked out with Claude, or I'd already heard the general idea.
- **No**: a known method, named as such, that I chose to test. Listed so the record is complete and honest.

## Honest summary

None of these parts is new on its own. Each one below has earlier research, and I link it. What I haven't found elsewhere (from a search on 19 Dec 2026, so not proof) is:

1. **The whole set put together at phone scale.** A model of about 100,000 numbers that holds no facts, a bank of checked cards outside it, plain-code hands that enforce "numbers only from cards", growth, merging and a study "heart", all trained on a phone in 12-minute doses.
2. **Many rounds of grow, then merge, then grow again,** on a phone, while keeping old skills. Research has grow-then-compress (Progress & Compress, CPG), but I haven't seen it measured over many rounds at this scale. That is the result most worth writing up next.
3. **A person's OK as a hard gate on facts.** The teacher model can teach the tiny model *how to ask*, but it can't put a fact in the bank without me.

## The table

| # | My name for it | Built | Found it on my own? | Research name |
|---|---|---|---|---|
| 1 | Tiny's fact bank outside the brain (zones, shelves, cards) | 14-15 Dec 2026 | Yes | Retrieval-augmented models; "cognitive core" |
| 2 | Hands: numbers only from cards | 15-16 Dec | Yes | Tool use; constrained decoding; retrieval gate |
| 3 | Pointing eye, Adam and Eve | 14-16 Dec | Yes | Pointer networks; position vs content attention |
| 4 | Growing new cells (silent child cell) | 14-16 Dec | Yes | Function-preserving growth (Net2Net); progressive networks |
| 5 | Freeze and replay | 16 Dec | Partly | Rehearsal / experience replay against catastrophic forgetting |
| 6 | Merge cells | 17 Dec | Partly | Knowledge distillation; born-again networks |
| 7 | The grow-then-merge loop | 17 Dec | Yes | Progress & Compress; Compacting, Picking and Growing (CPG) |
| 8 | Nudge (skip what it already knows) | 17 Dec | Yes | Selective Backprop; loss-based example skipping |
| 9 | Miss bank and the heart | 16-17 Dec | Yes | Hard-example mining; spaced repetition; active learning |
| 10 | Self-play on real cards | 17 Dec | No | Self-generated quizzes with a checker (related to self-training, STaR) |
| 11 | Noise training (on by default since 19 Dec) | 17 Dec | No | Noise / typo data augmentation |
| 12 | Spaced repetition boxes | 17 Dec | No | Spaced repetition (Leitner boxes) |
| 13 | Focus on misses, easy first (tested 19 Dec, taken out) | 17 Dec | No | Hard-example mining; curriculum learning |
| 14 | Teacher cards wait for my OK (the OK pile) | 16 Dec | Yes | Human-in-the-loop learning |
| 15 | Team mode (Gemma talks, tiny gives facts) | 17 Dec | Partly | Retrieval-augmented generation (RAG) |
| 16 | Doubt checker | idea 17-18 Dec; source clashes 17 Dec; rules built 21 Dec | Yes | Truth discovery; fact verification; consistency checking; integrity constraints / data validation |
| 17 | Verax's own talker with a fact slot (shelved 21 Dec: borrowed talkers instead) | 18 Dec | Partly | From-scratch small LM + tool calls; loss masking; constrained decoding |
| 18 | The judge | 18 Dec | Partly | Verifier / reward model |
| 19 | Gemma as teacher (wordings, lessons, chats) | 16-18 Dec | Partly | Distillation by data (synthetic training data) |
| 20 | Coding team split (talker plans, coder writes, hands test) | 19 Dec 2026 | Yes | Planner/executor split; task decomposition |
| 21 | Scribe memory cell (a notebook for the plan) | 19 Dec 2026 | Yes | Scratchpad; external / working memory |
| 22 | Merge by itself (when, how small, keep or throw away) | 19 Dec | Yes (rules from my report-reading; written with Claude) | Progress & Compress; CPG; architecture/size search |
| 23 | Teaser bank (checked code samples for the coder) | 19 Dec 2026 | Yes | Retrieval-augmented code generation; skill library |
| 24 | A moment of self-reflection (the breath, and stepping back) | 19 Dec 2026 | Yes (from how I work on a job; the checks written with Claude) | Self-refinement / self-critique; verification with tools; step-back prompting |
| 25 | Stop when learned (a lighter way to train) | 19 Dec 2026 | Partly (my goal: train without slamming the CPU; the rule came out of a test with Claude) | Early stopping |
| 26 | One engine, many chips (CPU matrix unit, 8-bit, room for the NPU and graphics chip) | 19 Dec 2026 | Partly (my push to use every part of the phone; the kernels written with Claude) | Quantization; hardware-specific kernels; heterogeneous computing |
| 27 | Time the NPU, and feed it the weights (the "loophole") | 19 Dec 2026 | Partly (the NPU and "make tiny bigger" were my ideas; weights-as-inputs came up with Claude) | Training on inference accelerators; dynamic weights |
| 28 | The packer (fill each batch with what it still needs) | 19 Dec 2026 (tested; only the self-play fix shipped) | Partly (my idea to pack work before shipping it to the engine; the crate ideas and the test with Claude) | Importance sampling; sequence bucketing; experience replay |
| 29 | The leech (quiz a big model, keep only what holds up) | 19 Dec 2026 (built; first Kaggle run still to do) | Yes (feeding tiny from Gemma 12B was my idea; asking each fact 3 ways and the source check came up with Claude) | Extracting knowledge from language models; self-consistency checks; symbolic knowledge distillation |
| 30 | The debunked shelf (keep what's wrong, and why) | 19 Dec 2026 (built; not tried on the phone yet) | Partly (my point that knowing what's wrong is half of calling BS; the shelf worked out with Claude) | Misconception data (TruthfulQA); negative examples; claim-checking databases |
| 31 | Engulf (swallow a page: learn how to ask about its new kinds, keep its values in the bank) | 19 Dec 2026 (tested off the phone; app PR 160 open) | Yes (my idea to "engulf" a page and let the heart settle it in; the wordings and the guard with Claude) | Continual learning with rehearsal; vocabulary expansion; early stopping; retrieval-augmented models |
| 32 | The wrong-thing rule (the reply must name the thing it asked tiny about) | 20 Dec 2026 | No (Claude suggested it after reading my judge test; I said yes) | Entity-level factual consistency; entity-swap checks |
| 33 | Random leech runs (every run pulls new facts) | 20 Dec 2026 (built; first random run on Kaggle still to do) | Yes (my ask that each run be random so it ends up knowing as much as possible; the done-list and Wikidata pool came up with Claude) | Knowledge-base crawling of language models; random sampling for coverage; novelty (skip what's known) |
| 34 | Fill empty kinds (draft cards for kinds tiny can ask about but has no cards for) | 20 Dec 2026 (built; first fill run on Kaggle still to do) | No (Claude offered filling them instead of dropping them; I said yes and asked to keep the heavy model work off the phone) | Gap-driven knowledge elicitation; active learning |
| 35 | The talker bake-off (does the bank make a borrowed talker truthful?) | 21 Dec 2026 (built; first Kaggle run still to do) | Partly (my call to use ready-made talkers and make them more factual, and to prove it; the test design came up with Claude) | Open-book vs closed-book QA; RAG evaluation; abstention on unanswerable questions; LLM-as-a-judge |
| 36 | The searcher (find bank cards by what a question means, not only its words) | 21 Dec 2026 (built; not tried on the phone yet) | No (Claude suggested a small searcher model; I said get it, along with an ear, a reader and a reasoner) | Dense retrieval; sentence embeddings; hybrid (word + meaning) search |
| 37 | Verax as a fact service for my other app (JobSite Quote reads my checked deck cards) | 21 Dec 2026 (built; not tried on the phone yet) | Yes (my idea: the estimator kept skipping and making up deck rules, so it should read them from Verax's checked bank; the endpoint design worked out with Claude) | Tool use / function calling; retrieval-augmented generation; knowledge base as a service; rule-based validation of LLM output |
| 38 | The scratchpad (a file Verax works a problem in, line by line, before it answers) | 21 Dec 2026 (built; tried off the phone, not on the phone yet) | Yes (my idea: a text file it does the work in, like running tests before you trust code) | Scratchpads / show-your-work; program-aided reasoning (PAL, Program of Thoughts); tool use with verification |
| 39 | Rules I change by talking, and a blueprint from the plan (JobSite job chat + CAD hands) | 21 Dec 2026 (built; not tried on the phone yet) | Yes (my idea: a wood deck isn't a composite deck, so I should be able to change the rules from the job's chat; and since Verax has CAD, the plan should become a drawing) | Semantic parsing into structured rules; human-in-the-loop knowledge editing; procedural (parametric) drawing |
| 40 | Crescen, a crew brain (voices and a door) | 24 Dec 2026 | Partly (the crew of specialists was my idea; the door is the standard one) | Mixture of experts (sparse gating) |
| 41 | Crescen's way of adding a skill (copy a voice, thaw the old parts, mix in old text) | 25 Dec 2026, tested on Kaggle 27-28 Dec | Partly (the goal and "fresh voice" were mine; copy-start and thaw came out of tests with Claude) | Expert expansion for lifelong learning; progressive networks; rehearsal |
| 42 | Dreaming instead of keeping old text | 28 Dec 2026 | Partly (my idea of keeping structure, not a copy; the research name came from Claude) | Generative replay |
| 43 | The sealed fact box inside the brain (the brain makes the key, unzip like a zip file) | 28 Dec 2026 | Yes (box, key, unpack-change-reseal and zip-back-out were my picture; the hash keys and bit guesses were worked out with Claude) | Key-value memory; product-key memory; retrieval with exact match |
| 40 | Fact cards that say when they are true (one thing can have several answers, and Verax asks which one is mine instead of picking) | 22 Dec 2026 (built; not tried on the phone yet) | Partly (I said the cards held facts wrong: a span is not one number, the spacing and load decide it; the "when" box and the asking worked out with Claude) | Context-dependent (qualified) facts, n-ary relations and qualifiers in knowledge graphs; ambiguous question answering; asking clarifying questions |

## Each idea in plain words

### 1. Tiny's fact bank outside the brain
- **Built:** 14-15 Dec 2026 on the phone (tiny-tower, then tiny-bank). First commit here 16 Dec (`tiny-mark.py`).
- **What it does:** the tiny model learns only *how to ask*. Facts sit in a bank on storage (zones, shelves, cards). Adding a fact means adding a card, not training.
- **Research name:** retrieval-augmented language models; Karpathy's "cognitive core" (a small model that reasons and looks facts up instead of memorising them).
- **Key papers:**
  - Borgeaud et al., *Improving language models by retrieving from trillions of tokens* (RETRO), 2021. https://arxiv.org/abs/2112.04426
  - Apple, *Pretraining with hierarchical memories: separating long-tail and common knowledge*, 2025 (a 160M "anchor" model plus a fetched memory bank). https://arxiv.org/abs/2510.02375
  - Allen-Zhu and Li, *Physics of Language Models: Part 3.3, Knowledge Capacity Scaling Laws*, 2024 (about 2 bits of knowledge per parameter, which is why a tiny model can't hold many facts). https://arxiv.org/abs/2404.05405
  - Karpathy, "cognitive core" post, 2025. https://x.com/karpathy/status/1938626382248149433
  - Wang et al., *KBLaM: Knowledge Base augmented Language Model*, 2024. https://arxiv.org/abs/2410.10450
- **How mine differs:** the index is an exact word-to-shelf table, not a vector search, and the model is about 100,000 numbers, small enough to train on a phone.

### 2. Hands: numbers only from cards
- **Built:** 15 Dec (tiny-talk), in this repo 16 Dec (`tiny-mark.py`). Same rule added to the talker 18 Dec (`talker/hands.py`, PR #7 and #8).
- **What it does:** plain code, not a model, fetches the card and enforces the rules. The model may not write a number or unit that isn't on the card. If it makes no sense, the hands say "i lost my way" instead of guessing.
- **Research name:** tool use (the model's `look` is a tool call); constrained decoding; a retrieval gate in code.
- **Key papers:**
  - Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools*, 2023. https://arxiv.org/abs/2302.04761
  - Geng et al., *Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning*, 2023. https://arxiv.org/abs/2305.13971
  - Liu and Ding, *A List a Model May Read Is Not a Lookup: In-Context Tool Registries Fix Over-Refusal but Not Fabrication*, 2026. A model given the list still made things up; a gate in code stopped it. That is the same bet my hands make. https://arxiv.org/abs/2612.15508
- **Known gap (shared with that paper):** typos and synonyms find nothing.

### 3. Pointing eye, Adam and Eve
- **Built:** 14-16 Dec (tiny-pair, tiny-point, tiny-mark).
- **What it does:** the model points at a word in the question instead of writing it, so it never needs to know thing-words. Adam looks by place, Eve looks by kind.
- **Research name:** pointer networks / copy attention; position-based vs content-based attention.
- **Key papers:**
  - Vinyals et al., *Pointer Networks*, 2015. https://arxiv.org/abs/1506.03134
  - He et al., *DeBERTa: Decoding-enhanced BERT with Disentangled Attention* (separates content and position in attention), 2020. https://arxiv.org/abs/2006.03654

### 4. Growing new cells
- **Built:** first as "aisles" and "children" in early phone tests (14-15 Dec). As `tiny-grow-runner.py` on 16 Dec (this repo). In the app 16 Dec (PR 69).
- **What it does:** adds a new cell whose output starts at exactly zero, plus rows for new words. On the day it grows, nothing it says changes (0 of 786 old answers changed). Then it trains the new parts.
- **Research name:** function-preserving network growth; zero-initialised residual branches; progressive networks.
- **Key papers:**
  - Chen, Goodfellow and Shlens, *Net2Net: Accelerating Learning via Knowledge Transfer*, 2015. https://arxiv.org/abs/1511.05641
  - Rusu et al., *Progressive Neural Networks*, 2016. https://arxiv.org/abs/1606.04671
  - Bachlechner et al., *ReZero is All You Need* (a gain that starts at zero), 2020. https://arxiv.org/abs/2003.04887

### 5. Freeze and replay
- **Built:** 16 Dec (`tiny-grow-runner.py`).
- **What it does:** old weights are locked; half of every batch repeats the old jobs. My test showed replay is what protects old skills, not freezing. With freezing alone, every old answer broke.
- **Research name:** rehearsal / replay against catastrophic forgetting; frozen weights.
- **Key papers:**
  - Robins, *Catastrophic Forgetting, Rehearsal and Pseudorehearsal*, 1995. https://doi.org/10.1080/09540099550039318
  - Kirkpatrick et al., *Overcoming catastrophic forgetting in neural networks* (EWC), 2017. https://arxiv.org/abs/1612.00796

### 6. Merge cells
- **Built:** 17 Dec (app PR 87). First phone merge the same day: 14 cells down to 4, score 98.1 vs 84.2 for the old brain, about twice as fast. The old brain is kept as a backup and the swap only happens if a score gate passes.
- **What it does:** folds all the grown child cells into a fresh small runner that learns every old job and every lesson again.
- **Research name:** knowledge distillation / model compression; born-again networks (a student the same size or smaller can match or beat its teacher).
- **Key papers:**
  - Hinton, Vinyals and Dean, *Distilling the Knowledge in a Neural Network*, 2015. https://arxiv.org/abs/1503.02531
  - Furlanello et al., *Born-Again Neural Networks*, 2018. https://arxiv.org/abs/1805.04770
- **How mine differs:** my merge retrains on the tasks and lessons, not on the old model's soft outputs, so it is closer to "retrain small on everything" than to classic logit distillation.

### 7. The grow-then-merge loop
- **Built:** 17 Dec, once merging existed: the merged 4-cell runner went on to grow a 5th cell for a new lesson the same day. App PR 140 (19 Dec) merges into 6 cells; PR 142 (open) lets tiny decide when to merge.
- **What it does:** grow when something new must be learned, merge when it gets big and slow, then keep growing. Like a body that adds then consolidates.
- **Research name:** Progress & Compress; Compacting, Picking and Growing (CPG).
- **Key papers:**
  - Schwarz et al., *Progress & Compress: A scalable framework for continual learning*, 2018. Closest match to my loop. https://arxiv.org/abs/1805.06370
  - Hung et al., *Compacting, Picking and Growing for Unforgetting Continual Learning*, NeurIPS 2019. https://arxiv.org/abs/1910.06562
- **What may be new:** many rounds of this on one tiny brain, measured for forgetting each round. First measured 19 Dec (off the phone): see idea 22 and `docs/verax-design.md`.

### 8. Nudge (skip what it already knows)
- **Built:** 17 Dec (app PR 105). On a trained brain: 28 steps per CPU-second instead of 10, same scores.
- **What it does:** skips the learning step on any problem where every scored word is already easy, so the phone only works where learning is needed. (Not to be confused with my older "nudge" rules in the hands, which stop an empty turn.)
- **Research name:** Selective Backprop; loss-based example skipping.
- **Key paper:** Jiang et al., *Accelerating Deep Learning by Focusing on the Biggest Losers* (Selective Backprop), 2019. https://arxiv.org/abs/1910.00762
- **How mine differs:** Selective Backprop skips easy examples *by chance*; mine is a hard cutoff on the worst word in the answer.

### 9. Miss bank and the heart
- **Built:** miss log 16 Dec (`tiny-grow-runner.py`). Miss bank and heart 17 Dec (app PR 110). Off-phone test: new wordings 94.6% to 99.5%, old skills kept, and it rested two thirds of the time.
- **What it does:** a slow background pulse checks a few fresh questions, files what it gets wrong, and re-reads each one until it gets it right twice in a row, like re-reading a page of a book. When nothing is waiting, it rests.
- **Research name:** hard-example mining; spaced repetition; active learning.
- **Key papers:**
  - Shrivastava et al., *Training Region-based Object Detectors with Online Hard Example Mining*, 2016. https://arxiv.org/abs/1604.03540
  - Amiri et al., *Repeat before Forgetting: Spaced Repetition for Efficient and Effective Training of Neural Networks*, 2017. https://aclanthology.org/D17-1255/

### 10. Self-play on real cards
- **Built:** 17 Dec (app PR 89). On new wordings: 261/300 with 15 wrong facts before, 300/300 with 0 wrong after.
- **What it does:** every 250 steps, tiny quizzes itself on real bank cards, checks each answer against the card, and drills what it missed.
- **Research name:** the word "self-play" usually means playing against yourself (as in AlphaZero). What I built is closer to self-generated quizzes with an exact checker.
- **Key paper (related):** Zelikman et al., *STaR: Bootstrapping Reasoning With Reasoning* (keep what checks out, learn from it), 2022. https://arxiv.org/abs/2203.14465

### 11. Noise training
- **Built:** 17 Dec (app PR 90, off by default). Noisy questions 294 to 298 of 300, clean unchanged.
- **Fair test, 19 Dec:** on a ~300-lesson brain (3 seeds, same start, same steps) it lifted new wordings from 92.1% to 93.3%, messy questions from 99.6% to 100%, and wrong facts went from 11 to 9 of 240. It had no speed cost. Turned on by default (app PR 145).
- **What it does:** adds typos, swapped words and a stray "um" to a quarter of the lesson questions.
- **Research name:** noise data augmentation.
- **Key paper:** Belinkov and Bisk, *Synthetic and Natural Noise Both Break Neural Machine Translation*, 2017. https://arxiv.org/abs/1711.02173

### 12. Spaced repetition boxes
- **Built:** 17 Dec (app PR 91). Old jobs 95.3% to 97.5%.
- **What it does:** each lesson and old job sits in a box from 1 to 4. Known ones are reviewed less often.
- **Research name:** spaced repetition (Leitner system).
- **Key paper:** Settles and Meeder, *A Trainable Spaced Repetition Model for Language Learning*, 2016. https://aclanthology.org/P16-1174/

### 13. Focus on misses, easy first
- **Built:** 17 Dec (app PR 88, off by default). Honest result: no gain at this size.
- **Fair test, 19 Dec:** on a ~300-lesson brain (3 seeds, scored from 25 to 3,000 steps), neither learned new lessons faster or scored higher than the defaults (self-play, spaced repetition, nudge). Both were taken out of the app (app PR 145). A likely reason: the nudge and spaced repetition already spend the effort where the misses are.
- **Research name:** hard-example mining; curriculum learning.
- **Key paper:** Bengio et al., *Curriculum Learning*, ICML 2009. https://doi.org/10.1145/1553374.1553380

### 14. Teacher cards wait for my OK (the OK pile)
- **Built:** 16 Dec (app PR 72), after the teacher filed two wrong building facts on its own. My rule: facts must be factual.
- **What it does:** any fact a bigger model suggests goes to an unchecked pile. Nothing is filed or trained on until I OK it. Cards keep their source, like a citation.
- **Research name:** human-in-the-loop machine learning.
- **Key paper:** Wu et al., *A Survey of Human-in-the-loop for Machine Learning*, 2021. https://arxiv.org/abs/2108.00941

### 15. Team mode (Gemma talks, tiny gives facts)
- **Built:** 17 Dec (app PR 99). In a test of four small borrowed talkers (135M to 600M), they stated 33-56 wrong values alone and 0-3 with tiny's bank behind them.
- **What it does:** a borrowed talker does the conversation; tiny's bank gives it checked facts word for word, and a footer shows which facts came from the bank.
- **Research name:** retrieval-augmented generation (RAG).
- **Key paper:** Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, 2020. https://arxiv.org/abs/2005.11401

### 16. Doubt checker
- **Built:** idea 17-18 Dec. The first piece, flagging cards where two sources disagree ("source clashes"), was built 17 Dec in the science zone (app PR 111). The rules came 21 Dec (app PR 186): out-of-range values (below absolute zero, denser than osmium, higher than Everest, Mohs over 10), rules between one thing's facts (boiling above melting, a compound's molar mass matching its formula, an element's mass and symbol matching the periodic table, a country's people per km² being possible), and the odd one out (a value 100 times off from the rest of its kind, a likely unit slip). A doubt is a red note with the reason; nothing is changed without my tap, and "Look it up" reads the thing's Wikipedia page. Plain rules, no model, so it costs nothing on the phone.
- **What it does (goal):** call BS the way I do on a job: check new facts against basic rules and against each other, and flag clashes for me.
- **Research name:** truth discovery (deciding which source to trust when they disagree); fact verification; consistency checking.
- **Key papers:**
  - Li et al., *A Survey on Truth Discovery*, 2015. https://arxiv.org/abs/1505.02463
  - Thorne et al., *FEVER: a large-scale dataset for Fact Extraction and VERification*, 2018. https://arxiv.org/abs/1803.05355
  - Rekatsinas et al., *HoloClean: Holistic Data Repairs with Probabilistic Inference*, 2017 (rules between facts, "denial constraints", used to find bad data). https://arxiv.org/abs/1702.00820

### 17. Verax's own talker with a fact slot
- **Built:** 18 Dec (this repo, `talker/`, PR #5, then #7 and #8). Trained from random weights on Kaggle's free GPU. Base run: 0 made-up numbers in 500 tries.
- **What it does:** a from-scratch talker writes `[tiny: thing kind]` and stops. Tiny's bank answers into a `<fact>` slot, and the talker copies it. The talker is never trained on what goes inside the slot, so values can only come from tiny.
- **Research name:** small language models trained from scratch; tool calls; loss masking; constrained decoding.
- **Key papers:**
  - Eldan and Li, *TinyStories: How Small Can Language Models Be and Still Speak Coherent English?*, 2023 (also the talker's English data). https://arxiv.org/abs/2305.07759
  - Schick et al., Toolformer (above). https://arxiv.org/abs/2302.04761
- **How mine differs:** masking the fact values out of the loss, so the talker can't learn facts even by accident. I haven't found that exact rule in the papers above.

### 18. The judge
- **Built:** 18 Dec (this repo, `talker/judge.py`, PR #6).
- **What it does:** a second small from-scratch model reads a finished reply and says `ok` or names the problem (changed value, made-up value, wrong thing, left out). It is compared honestly against plain rules: rules 70%, judge 73%, both together 94% on a small CPU test.
- **Kaggle test, 20 Dec 2026** (things never seen in training): scripted replies broken on purpose, rules 71%, judge 97%, both 98%, judge false alarms 2%. On the talker's own 500 replies, both together caught all 77 problems with no false alarms. Weak spot: "wrong thing" (a real value pinned on the wrong thing), rules 0%, judge 71-78%. See 32.
- **Research name:** verifier / reward model.
- **Key papers:**
  - Cobbe et al., *Training Verifiers to Solve Math Word Problems*, 2021. https://arxiv.org/abs/2110.14168
  - Ouyang et al., *Training language models to follow instructions with human feedback* (reward models), 2022. https://arxiv.org/abs/2203.02155

### 19. Gemma as teacher
- **Built:** 16 Dec (app PR 71: Gemma writes question wordings and lessons for tiny). 18 Dec: optional teacher-written chats for the talker (`USE_TEACHER` switch), so I can compare a "pure" run with a taught one.
- **What it does:** a bigger model writes training text. It teaches wording, never facts.
- **Research name:** distillation by data / synthetic training data.
- **Key papers:**
  - Wang et al., *Self-Instruct: Aligning Language Models with Self-Generated Instructions*, 2022. https://arxiv.org/abs/2212.10560
  - Eldan and Li, TinyStories (above), which trained small models on text written by a bigger one. https://arxiv.org/abs/2305.07759

### 20. Coding team split
- **Idea:** 19 Dec 2026. **Built:** 19 Dec 2026 (app PR 144), together with the scribe (21).
- **What it does:** a talker doesn't need to write code, and a coder can't be asked in plain words. That's the problem. So split the job: the talker (Gemma) turns my plain-words request into a short, exact job list, 2 to 6 steps that each name a function. A small code-only model writes one step at a time from that list. Tiny supplies the facts, and the code hands check each step. A step that fails the check goes back to the coder once with the reason, then waits for me.
- **Research name:** planner/executor split; task decomposition; decomposing a program into functions; self-debugging from feedback.
- **Key papers:**
  - Zhou et al., *Least-to-Most Prompting Enables Complex Reasoning in Large Language Models* (break a problem into smaller steps first), 2022. https://arxiv.org/abs/2205.10625
  - Wang et al., *Plan-and-Solve Prompting* (plan first, then carry out the plan), 2023. https://arxiv.org/abs/2305.04091
  - Shen et al., *HuggingGPT* (one model plans, other models do the parts), 2023. https://arxiv.org/abs/2303.17580
  - Zelikman et al., *Parsel: Algorithmic Reasoning with Language Models by Composing Decompositions* (write a program as named functions, one at a time), 2022. https://arxiv.org/abs/2212.10561
  - Chen et al., *Teaching Large Language Models to Self-Debug* (fix code from the checker's feedback), 2023. https://arxiv.org/abs/2304.05128

### 21. Scribe memory cell
- **Idea:** 19 Dec 2026. **Built:** 19 Dec 2026 (app PR 144).
- **What it does:** a scribe keeps a notebook for one coding task and keeps the ball rolling: it decides who acts next and hands each step out. The notebook is grouped by team member: the goal and plan (talker), one line per part written so far (coder), facts (tiny), check results (hands), and my notes. The coder only ever sees the goal, those one-line notes, the facts, my notes and its one step. It never sees the whole chat or the earlier code, so its prompt stays the same size however long the job gets. I can read, edit and clear the notebook in the chat.
- **Research name:** scratchpad; external / working memory.
- **Key papers:**
  - Nye et al., *Show Your Work: Scratchpads for Intermediate Computation with Language Models*, 2021. https://arxiv.org/abs/2112.00114
  - Graves, Wayne and Danihelka, *Neural Turing Machines* (a network with memory it can read and write), 2014. https://arxiv.org/abs/1410.5401
  - Packer et al., *MemGPT: Towards LLMs as Operating Systems* (a model that keeps its own notes outside its context), 2023. https://arxiv.org/abs/2310.08560
- **Result (19 Dec 2026, off the phone, small coders on a 4-core CPU):** 8 coding tasks of 4 to 6 functions each (lumber list, stud count, paint, stairs, concrete and others), graded by running 35 hidden tests, 2 tries each (1 for Qwen 2.5, the slowest here). The same plan was used for every way of working:

  | Coder | Whole program at once | Chat, one step per message | Scribe | Scribe without the check |
  |---|---|---|---|---|
  | Qwen 3 1.7B (2 tries) | 49/70 tests, prompt up to 369 | 48/70, prompt up to 2,591 | **51/70**, prompt up to 483 | 47/70 |
  | Qwen 2.5 1.5B (1 try) | 19/35, up to 365 | **20/35**, up to 2,857 | 18/35, up to 501 | 17/35 |
  | Qwen 3 0.6B (2 tries) | **27/70** | **27/70** | 13/70 | 11/70 |

  Time per task (1.7B): chat 103 s, whole at once 32 s, scribe 20 s.

  What it shows: on jobs this short, the scribe doesn't make the code more right. With the 1.5B to 1.7B coders it scored about the same as working without it (within a couple of tests). What it does change is size and speed: the coder's prompt stays flat, about a fifth of the chat way's by the last step, and the 1.7B run was about 5 times faster than the chat way. The hands' check is what helps the score: turning it off cost 1 to 4 tests. A 0.6B coder did clearly worse with the scribe, because it often couldn't write a step in the expected shape, and one stuck step stops the line. So the scribe fits a coder of about 1.5B and up, which is what the phone uses (Qwen 2.5 Coder 1.5B or 7B). The real test is a longer job: past about 6 steps the chat way starts dropping old turns, while the scribe's notes keep every part. That wasn't tested yet.
  Honest limits: these are my own small tasks. Some fixes to the hands' check were made after looking at the first runs on these same tasks. Qwen 2.5 Coder itself wasn't reachable from the test machine, so similar models stood in. The check can't run code on the phone, and it hasn't been tried on the phone yet.

### 22. Merge by itself
- **Built:** 19 Dec 2026, app PR 142 (not yet tried on the phone).
- **What it does:** decides by itself, from the numbers in the training report, when to merge (3 cells grown since the last merge, newest lessons learned, every old job at 90%+), how small (start at 6 cells, one fewer after each merge that passes, never a size that failed), and when to throw a merge away (4 checks without passing, or no new best in 2 checks). The old brain is never touched, and wrong facts may not go up.
- **Result (off the phone, 19 Dec):** light load: 6 merges in 8 rounds, all passed, settled at 4 cells. Heavy load: 6 cells failed and was thrown away, settled at 7 cells. Old skills stayed the same as a copy that never merged, and wrong facts stayed at 0. Details and charts in `docs/verax-design.md`.
- **Research name:** Progress & Compress and CPG (grow, then compress, repeat); picking the smallest size that still passes is a simple form of architecture/size search.
- **Key papers:** Schwarz et al. 2018 (https://arxiv.org/abs/1805.06370); Hung et al. 2019 (https://arxiv.org/abs/1910.06562); Hinton, Vinyals and Dean, *Distilling the Knowledge in a Neural Network*, 2015 (https://arxiv.org/abs/1503.02531).

## Speed-up tests, 19 December 2026

All on the same ~300-lesson brain, with the real engine and app code, off the phone. "Defaults" means self-play, spaced repetition and the nudge on.

| Idea | Research name | Result | Kept? |
|---|---|---|---|
| Train near-duplicate lessons once (lessons one word apart) | Data pruning / deduplication (Lee et al. 2021, https://arxiv.org/abs/2107.06499) | Same scores, same speed. Spaced repetition already rests lessons it knows. | No |
| Train only a small core set (1 or 2 lessons per kind) from scratch | Coreset selection / dataset distillation (Wang et al. 2018, https://arxiv.org/abs/1811.10959) | 1 per kind (42 lessons): new fact wordings still 99-100%, so card wordings compress very well. But small talk and math lessons stay unlearned: the lesson pile sits at 88% vs 98.75% with all 295, and 2 per kind reaches about 95%. No faster per step. | No (the finding stays) |
| Soft targets in a merge (the old brain shows its whole spread of chances) | Knowledge distillation (Hinton et al. 2015) | Same end scores, a bit steadier, but each step was about 3.5 times slower here (the teacher runs too). The test merge started near the bar, so it is weak evidence. | No |
| 8-bit numbers | Quantization (Jacob et al. 2017, https://arxiv.org/abs/1712.05877) | Rounding every weight to 8 bits changed no answer at all (4 bits did: wrong facts 2 to 9). On a trained brain the locked base cells' forward pass is about 2/3 of a step, so 8-bit math there could give up to about 1.5 times the steps per second. Needs new engine code and a phone timing. | Built 19 Dec (app PR 152, idea 26); speed needs the phone |
| Early exit (easy problems stop after the first cells) | Early-exit networks (Teerapittayanon et al. 2016, https://arxiv.org/abs/1709.01686) | Doesn't fit Verax: the newest skills live in the last (child) cells, so exiting early skips exactly what is being learned, and it needs an extra answer head that the merge would have to rebuild. The nudge already skips the learning half on sure problems. | No |

### 23. Teaser bank
- **Idea:** 19 Dec 2026. **Built:** 19 Dec 2026 (app PR 144).
- **What it does:** a bank for coding, where a card is a small code sample, not a fact (I call them teasers). When a scribe step passes the hands' check, its function is offered as a teaser. It waits for my OK, like every other card. Only OK'd teasers go to the coder, when a step's words match the teaser's.
- **Research name:** retrieval-augmented code generation; skill library.
- **Key papers:**
  - Parvez et al., *Retrieval Augmented Code Generation and Summarization*, 2021. https://arxiv.org/abs/2108.11601
  - Wang et al., *Voyager: An Open-Ended Embodied Agent with Large Language Models* (keeps a library of code skills that worked and reuses them), 2023. https://arxiv.org/abs/2305.16291
- **Not measured yet.** It needs a few real tasks first, so the bank has something in it.

### 24. A moment of self-reflection (the breath, and stepping back)
- **Idea:** 19 Dec 2026. At work there are moments when I just have to take a moment to breathe. Not upset or mad, just a moment to pull my thoughts together. I wanted Verax to do the same. **Built:** 19 Dec 2026, app PR 149 (not yet tried on the phone).
- **What it does:** two things.
  - **The breath.** Before an answer is final, Verax rereads the question and its own draft against what it really knows: tiny's checked cards and what the hands worked out. Plain rules look for four things: a value that isn't tiny's, an answer that skips the fact it was asked for, "I don't know" when tiny has the card, and a guessed number when tiny has no card. If something looks off, it takes one breath. It writes the answer again with a short note on what looked wrong, and keeps whichever draft has fewer problems. One breath only, never a loop.
  - **Stepping back.** When I push back twice in a row ("that's wrong", "still wrong"), it doesn't keep pushing the same way. It rereads the question I actually asked (so tiny's cards for it come back), is told that its last answers were called wrong, says what it isn't sure of, asks for a missing number instead of guessing, and writes cooler (a lower temperature).
- **Result (off the phone, 19 Dec):** I tested the app's own code with two small borrowed brains (Qwen 3 1.7B and 0.6B, on a cloud CPU), 52 questions asked 3 times each. With the breath, fact answers went from 103 to 105 right of 108 (1.7B) and 103 to 106 (0.6B), and the 0.6B's wrong values went from 5 to 2. It never made a right answer wrong, it almost never fired on jobs (writing, explaining, lists), and it cost about 0.1 s a reply on average. Stepping back: after a brain had guessed twice and been told "That's wrong" and then "Still wrong", it guessed another number 21 times in 24 without stepping back (1.7B) and once with it (0.6B: 24 to 7). Gemma, the phone's real brain, still has to be tested on the phone.
- **Research name:** self-refinement / self-critique (a model checks and rewrites its own draft); verification with tools (the check uses outside facts, not the model's own opinion); step-back prompting (step back to the bigger question before answering).
- **Key papers:**
  - Madaan et al., *Self-Refine: Iterative Refinement with Self-Feedback*, 2023. https://arxiv.org/abs/2303.17651
  - Gou et al., *CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing*, 2023. https://arxiv.org/abs/2305.11738
  - Dhuliawala et al., *Chain-of-Verification Reduces Hallucination in Large Language Models*, 2023. https://arxiv.org/abs/2309.11495
  - Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*, 2023 (why the check uses tiny's cards, not the model's own opinion). https://arxiv.org/abs/2310.01798
  - Zheng et al., *Take a Step Back: Evoking Reasoning via Abstraction in Large Language Models*, 2023. https://arxiv.org/abs/2310.06117
- **How mine differs:** the reread is judged by plain rules against checked cards, never by the model grading itself, and there is exactly one breath. Stepping back starts when the person pushes back, not when the model decides to.

## Lighter learning, 19 December 2026

My point: we're supposed to be making something completely different from how the others do it, and there has to be a way to train that isn't so hard on the CPU. So before building anything, Claude tried learning rules that skip backprop (the expensive "learning half" of each step) on the old height test. The setup was 3 tiny-mark brains at 12,000 steps and 4 lessons about a card kind they had never seen, off the phone in NumPy, averaged over the 3 brains.

| Way of learning | Research name | CPU-s | Never-taught wordings | Wrong facts | Kept? |
|---|---|---|---|---|---|
| Today's way (grow, freeze, replay, 1,500 backprop steps) | Rehearsal + growth | 195 | 76% | 0 | (baseline) |
| New words only, 1,500 steps | Fine-tuning | 162 | 94% | 0 | - |
| **New words only, 100 steps** | **Early stopping** | **11** | **94%** | **0** | **Yes: stop when learned** |
| Last layer only, no backprop into the cells | Delta rule / linear probe | 55 | 81% | ~1% | No (1 of 3 brains lost old skills) |
| Last layer, then a short backprop | Hybrid local + global learning | 84 | 83% | 0 | No (not better than stopping early) |
| Write each miss straight into a memory cell | kNN-LM; memory editing (Khandelwal et al. 2019, https://arxiv.org/abs/1911.00172) | 2 | 0% | 13-50% | No: makes up facts |
| One-shot "fire together, wire together" | Hebbian learning | 3 | 0% | 25-50% | No: makes up facts |

What it showed: the waste was not backprop itself. It was training long after the lesson was already learned. 100 steps did what 1,500 did, for about 15 times less CPU. The two rules with no slopes at all (memory write-in, Hebbian) learned the labels but wrote the wrong card name or a garbled number. That breaks Verax's first rule, so they are out. Not tried, and why: forward-forward (Hinton 2022) is a poor fit for a ring of cells with attention, NoProp (2025, https://arxiv.org/abs/2503.24322) has only been shown on pictures, and zeroth-order learning (MeZO, https://arxiv.org/abs/2305.17333) needs many more steps. MeZO does need only forward passes, though, so the NPU could run it someday.

Bits (per-column rounding, 786 whole questions, 3 brains): 8-bit and 4-bit changed 0 to 2 answers. 3-bit gave 1-12% wrong facts. 2-bit gave 41-77% wrong facts, so it only works for a brain trained in 2-bit from the start (BitNet). Rounding the rows too, to run the sums in whole numbers, still changed 0 answers.

### 25. Stop when learned
- **Built:** 19 Dec 2026, app PR 151 (not yet tried on the phone).
- **What it does:** every 100 steps, a dose takes a quick quiz with no learning. Once the lessons score 99% and every old job scores 90%, twice in a row, with no self-play misses left, the dose ends early. Auto then rests until new lessons come in.
- **Research name:** early stopping.
- **Key paper:** Prechelt, *Early Stopping — But When?*, 1998 (in *Neural Networks: Tricks of the Trade*). https://doi.org/10.1007/3-540-49430-8_3
- **How mine differs:** it stops on "learned and nothing forgotten" (lessons and every old job, plus self-play), not on a held-out loss, and auto then waits for something new to learn.
- **Fix, app PR 154:** self-play never cleared a miss once it learned it, so the stop never fired. With the fix, a dose of 30 fresh lessons stops at 300-600 steps instead of running 3,000 (about 31-44 CPU-s instead of ~175 off the phone).

### 26. One engine, many chips
- **Built:** 19 Dec 2026, app PR 152 (not yet tried on the phone).
- **What it does:** the engine's multiplies sit behind one switch-board, so each part can run on whichever chip does it best. There are two CPU ways today. One is the CPU's new matrix unit (Arm SME on the Snapdragon 8 Elite Gen 5): same numbers, and it matched tiny-mark.py on every check on an emulated chip. The other is 8-bit locked cells: frozen cells keep 8-bit weights and add up whole numbers (0 of 1,080 trained-shape marks changed, 4 of 1,080 new-shape marks). A Lab stopwatch times each way on the phone. The NPU and the graphics chip plug in at the same place later.
- **Research name:** quantization; hardware-specific kernels; heterogeneous computing.
- **Key papers:** Jacob et al. 2017 (https://arxiv.org/abs/1712.05877); Dettmers et al., *LLM.int8()*, 2022 (https://arxiv.org/abs/2208.07339).

### 27. Time the NPU, and feed it the weights
- **Built:** 19 Dec 2026, app PR 153 (not yet tried on the phone).
- **What it does:** a Lab button fetches Qualcomm's NPU runtime once. It then times models shaped like tiny's forward pass on the NPU and on the CPU: tiny as it is, a wider tiny, one single call (the fixed cost), and a version where every weight is fed in at each run. That last one is the "loophole": NPUs expect weights fixed inside the model, but training changes them every step.
- **Research name:** training on inference accelerators; dynamic weights. A toy training graph has run on this exact chip's NPU (ExecuTorch PR 24205, Oct 2026, not merged).
- **Not measured yet:** it needs the phone.

### 28. The packer
- **Tested:** 19 Dec 2026, off the phone (real app code, 3 seeds, 30 fresh lessons on a 295-lesson brain). Only the self-play fix it turned up shipped (app PR 154).
- **What it found:** about 90% of the problems in a dose were already known. The nudge skipped their learning half, but reading them was still about 85% of the engine's time. Drawing batches toward the kinds that still miss saved nothing at the same batch size, because the misses are scattered across every kind. Smaller batches (32 or 16) cut CPU by 30-50% but added wrong facts on wordings it was never taught (about 22-28 of 240 vs 10-23). Length bins gave nothing, because the engine already trims padding per problem. Mixed crates were already there: old jobs ride in every batch.
- **What it led to:** the biggest saving was elsewhere. The stop-when-learned gate never fired (see 25). The next step is screening the known 85% on another chip, so the CPU only learns from the 10% it gets wrong. The engine now flags known problems for that.
- **Research name:** importance sampling for training; sequence bucketing; experience replay.
- **Key paper:** Katharopoulos & Fleuret, *Not All Samples Are Created Equal: Deep Learning with Importance Sampling*, 2018. https://arxiv.org/abs/1803.00942

## Feeding tiny, 19 December 2026

### 29. The leech
- **Built:** 19 Dec 2026, verax `leech/` (Kaggle notebook) and app PR (see the app's history for that date). The first real run on Kaggle is still to do.
- **What it does:** a big model's facts can't be copied out of its weights, so the leech asks for them. A Kaggle notebook quizzes Gemma 4 12B (Apache 2.0) on 26 topics, from elements and countries to woods, insulation and units. Gemma lists the things twice, and only things on both lists stay. Each fact is asked 3 ways. If the answers disagree, Gemma was guessing, and the fact is dropped. Answers that agree are checked against Wikidata or PubChem where they can be. What holds up goes to the phone's unchecked pile and waits for my OK, spot-checked one topic at a time. Facts with no source to check them get a red note, so I check those one by one. Gemma also writes practice wordings for each new kind, so tiny can drill it.
- **Research name:** extracting knowledge from language models (language models as knowledge bases); self-consistency as a sign of guessing; symbolic knowledge distillation (a big model's knowledge turned into a checked, readable store).
- **Key papers:** Petroni et al., *Language Models as Knowledge Bases?*, 2019 (https://arxiv.org/abs/1909.01066); Cohen et al., *Crawling the Internal Knowledge-Base of Language Models*, 2023 (https://arxiv.org/abs/2301.12810); Manakul et al., *SelfCheckGPT*, 2023 (https://arxiv.org/abs/2303.08896); West et al., *Symbolic Knowledge Distillation*, 2021 (https://arxiv.org/abs/2110.07178).
- **How mine differs:** the facts end up as cards in a bank outside a model of about 100,000 numbers, each with a source and my OK, rather than in another model's weights. A guess is caught three ways: by the wordings disagreeing, by a source, and by me.
- **First run, 19 Dec 2026** (Kaggle, 48 min, Gemma 4 12B in 4-bit): 275 cards, 243 of them matched Wikidata or PubChem. 150 facts were caught as bluffs because the 3 wordings disagreed, and 27 were clashes where Gemma was sure but Wikidata disagreed. Element symbols (56 of 56), atomic numbers, capitals, continents, currencies, languages and cities all agreed and matched. Boiling points were the weakest (30 of 56 bluffs). The clashes cut both ways. Gemma was wrong on some (copper's boiling point given as its melting point, niobium's atomic number, Jupiter's radius given for Saturn, silicon's melting point in kelvin). Wikidata's first value was the odd one out on others (magnesium, titanium, bromine and bismuth density, silver's boiling point). So a clash goes to me to decide, not straight onto the shelf as Gemma's mistake.

### 30. The debunked shelf
- **Built:** 19 Dec 2026, app PR (same day as 29). Not tried on the phone yet.
- **What it does:** wrong facts don't just vanish. Every card I drop, every old value I replace with a source's, and every bluff or clash the leech catches is kept, with why it's wrong and the right value when it's known. The leech's finds wait for my look ("It's wrong" or "Not wrong"). A wrong value I've confirmed is never learned again, and an unconfirmed one gets a red note when it shows up in the pile, a trap for the doubt checker (16). In Ask tiny and team mode, Verax can say "people say X, but it's Y". The shelf exports to the leech notebook, so Kaggle never re-learns those either.
- **Research name:** misconception data (questions people and models commonly get wrong); negative examples; claim-checking databases.
- **Key paper:** Lin et al., *TruthfulQA: Measuring How Models Mimic Human Falsehoods*, 2021 (https://arxiv.org/abs/2109.07958).
- **How mine differs:** the shelf is mine and grows from my own drops and checks, sits beside the bank (not in a test set), and is used both to block bad facts and to correct people in conversation.

### 31. Engulf a page
- **Built:** 19 Dec 2026. Tested off the phone first (Python tiny-mark, 3 brains), then app PR 160 (open, not yet tried on the phone).
- **What it does:** a page is read into cards, and I OK them. Any kind of card tiny doesn't know yet ("length", "grade", "moisture") gets practice wordings in the lesson pile, and Start auto drills them until they're learned, while the old lessons keep being replayed. Only *how to ask* goes into the weights. The values stay on the cards. If a dose leaves the old jobs clearly worse, the brain from before that dose is put back.
- **Result (off the phone, 19 Dec):** a 40-card Lumber page with 4 new kinds was learned in 400 to 500 steps. Taught wordings scored 100% and wordings it never practised scored 97%, with no made-up values. Old skills were kept (6 to 10 of 786 answers changed). A Concrete page afterwards took 300 to 400 more steps, and the Lumber page stayed at 100%. Growing a new cell didn't help. The old fixed 1,500 steps cost about 3.5 times as much and once damaged old skills.
- **Research name:** continual learning with rehearsal (experience replay), vocabulary expansion, early stopping, and a retrieval-augmented design where facts live outside the model.
- **Key papers:** Rolnick et al., *Experience Replay for Continual Learning*, 2019 (https://arxiv.org/abs/1811.11682); Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, 2020 (https://arxiv.org/abs/2005.11401).

## Checking replies, 20 December 2026

### 32. The wrong-thing rule
- **Built:** 20 Dec 2026, this repo (`talker/judge_data.py`, `wrong_thing_check`, part of `rule_check`).
- **What it does:** plain code, no model. Every thing the reply names ("the height of X", "X has a height of", "X's height", "X: 5 feet") must be a thing it asked tiny about, and each value tiny gave must sit on its own thing and kind, not a neighbour's. "It", "its" and "The height is 5 feet" name no thing, so they pass. It is lenient about "the oak" or "an adult elephant" for "oak" and "elephant". Only a different name counts as wrong.
- **Why:** the judge garbles names the same way the talker does ("malta", "e tore"), so it missed about a quarter of wrong-thing replies and raised a few false alarms on good ones. A rule doesn't garble.
- **Result (20 Dec, off Kaggle, the same scripted test set as the Kaggle report, seed 12):** wrong-thing caught by rules went from 0% to 100% (99 of 99), with false alarms on the 1,376 good replies still 0%. All problems caught by rules alone: 71% to 77%. The same on 20,000 more test chats (675 wrong-thing, 9,072 good) and 20,000 chats built from training things and made-up names: 100% caught, 0 false alarms. Since the rules now catch every wrong-thing reply here, "both" for wrong-thing should go from 71% to 100%; the next Kaggle report will show it, along with the numbers on the talker's own replies, which need the trained talker.
- **Limit:** the talker's own replies sometimes misspell a name ("studior" for "stud"). The rule calls that the wrong thing. That is a real fault in the reply, so the answer key used to label the talker's replies now calls it that too.
- **Research name:** entity-level factual consistency; entity-swap checks (swapping a name is also how FactCC makes its broken training examples, the same way our judge's practice replies are broken).
- **Key papers:** Kryściński et al., *Evaluating the Factual Consistency of Abstractive Text Summarization* (FactCC), 2019 (https://arxiv.org/abs/1910.12840); Nan et al., *Entity-level Factual Consistency of Abstractive Text Summarization*, 2021 (https://arxiv.org/abs/2102.09130).
- **How mine differs:** the check doesn't compare against a source document. It compares against the exact asks the talker sent to tiny, which are in the reply itself, so it needs no model and no answer key.

## Feeding tiny, 20 December 2026

### 33. Random leech runs
- **Built:** 20 Dec 2026, verax `leech/` (random seed, done-list, Wikidata pool) and an app change (Lab → Debunked shelf → Export for leech now also lists the facts the bank and the pile already have).
- **Why:** Gemma 12B is frozen, and the first leech asked it the same way every time, so a second run mostly pulled the same facts again. The leech doesn't get smarter by itself. The bank only grows if each run reaches new things.
- **What it does:** each run gets a new random seed (kept in the report, so a run can be repeated). The topics come in a random order, so a time cut doesn't always land on the same ones. Gemma is asked for a different slice each time: names starting with 5 random letters, and "leave out these, they're done". Up to half of each topic's things are random well-known things from Wikidata (at least 40 Wikipedia articles, one-word names), so the pool keeps growing past the things Gemma lists first. Anything the bank, the pile, the debunked shelf or an earlier run already has is skipped before Gemma is asked. Each run writes `leech-done.txt`, and attaching the last run's output to the next one is enough; the notebook finds it by itself. The 3-way asking and the source check are unchanged.
- **Research name:** crawling a language model's knowledge instead of asking a fixed list; random sampling for coverage; skipping what's known (novelty).
- **Key paper:** Cohen et al., *Crawling the Internal Knowledge-Base of Language Models*, 2023 (https://arxiv.org/abs/2301.12810).
- **How mine differs:** the crawl is steered by what my own bank already holds, and the new things partly come from an outside source (Wikidata) rather than only from the model, so Gemma is also quizzed on things it didn't think of first.
- **Limits:** topics with no Wikidata class (animals, woods, foods, sports, instruments, insulation, inventions) only get Gemma's own lists, so they will run dry first and then say "nothing new this time". Wikidata things Gemma doesn't know come back UNKNOWN and are dropped quietly, which costs a little GPU time.

### 34. Fill empty kinds
- **Built:** 20 Dec 2026, verax `leech/fill.py` and an app change (Lab → Debunked shelf → Export for leech now also lists the kinds with no cards, with tiny's own wordings).
- **Why:** reading pages teaches tiny how a question is worded ("what is the origin of X") before the bank has a single card of that kind, so tiny can ask but never answer. Dropping those kinds throws the learning away.
- **What it does:** the leech asks Gemma what the wordings are about (what kind of things, what the kind means, a shelf name), then runs the kind like any topic, using tiny's own wordings as the 3 ways to ask. Answers that disagree are caught bluffs. Where the kind has an obvious Wikidata property (origin, product, maker, material...) the answer is checked; a mismatch is a red note on the card, not a clash, because free-text answers differ in spelling. These kinds run first. Every card waits for my OK. On the phone, a small "Draft a few here" asks the picked teacher for a handful, only while charging and cool.
- **Research name:** gap-driven (targeted) knowledge elicitation; active learning (ask for what you lack, not more of what you have).
- **Key paper:** Settles, *Active Learning Literature Survey*, 2009 (https://burrsettles.com/pub/settles.activelearning.pdf).
- **How mine differs:** the gap is found by comparing what tiny can ask about with what the bank can answer, and the fill comes from a bigger model quizzed 3 ways, not from a person labelling.

### 35. The talker bake-off
- **Built:** 21 Dec 2026 (verax `bakeoff/`; phone export in field-brain).
- **Why:** on 21 Dec I stepped away from building my own talker. A private builder won't match what's already built, but tiny's bank can help those talkers speak more factually. This test measures that.
- **What it does:** each borrowed talker answers the same questions twice, alone and with tiny's bank the way team mode gives it. The questions are my benchmark sets, a quiz on my own checked cards, and questions about made-up things (the right answer is "I don't know"). Exact checks grade first, then a bigger model that isn't one of the talkers. The report shows, per talker, how often it's right and how often it makes something up, with and without the bank.
- **Research name:** open-book vs closed-book question answering; retrieval-augmented generation (RAG) evaluation; abstention on unanswerable questions; LLM-as-a-judge grading.
- **Key papers:**
  - Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, 2020. https://arxiv.org/abs/2005.11401
  - Yin et al., *Do Large Language Models Know What They Don't Know?*, 2023 (unanswerable questions). https://arxiv.org/abs/2305.18153
  - Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, 2023. https://arxiv.org/abs/2306.05685
- **How mine differs:** the "retrieval" is a hand-checked bank of exact cards, not text passages, and the test counts made-up answers on purpose, not only right ones.

### 36. The searcher
- **Built:** 21 Dec 2026 (field-brain app PR; credits above).
- **Why:** tiny only found a card when the question used the card's own words. "How hot does iron get before it runs" names iron but not "melting point", so team mode sent iron's first few cards and could miss the one asked.
- **What it does:** a small borrowed model (all-MiniLM-L6-v2, 23 MB on the phone) turns each card's name ("iron melting point") and each question into 384 numbers. Lines that mean the same thing land close together. Before each team answer, the closest cards go to the talker along with the ones words found. Words still come first, and a card it finds is marked "(by meaning)" under the reply. Off the phone, on 212 cards and 35 oddly worded questions, the right card came first for 32 and in the top 3 for 34. Small talk ("hi how are you", "set the alarm for 6") scored no higher than 0.35, under the 0.45 cut-off.
- **Research name:** dense retrieval with sentence embeddings; hybrid search (keyword plus embedding).
- **Key papers:**
  - Reimers and Gurevych, *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*, 2019. https://arxiv.org/abs/1908.10084
  - Wang et al., *MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers*, 2020. https://arxiv.org/abs/2002.10957
  - Karpukhin et al., *Dense Passage Retrieval for Open-Domain Question Answering*, 2020. https://arxiv.org/abs/2004.04906
- **How mine differs:** it searches card names in a hand-checked bank, not text passages. The value always comes from the card itself, never from the model.

### 37. Verax as a fact service (JobSite Quote)
- **Built:** 21 Dec 2026 (field-brain app PR and JobSite Quote PR).
- **Why:** my estimating app, JobSite Quote, uses a big cloud AI to write quotes. On a real 2-story deck it kept leaving out post caps, putting 4x4 posts where 6x6 were needed, and pricing balusters with no guard posts, even with strict rules in its prompt. Rerunning it didn't help. It treats a rule as a suggestion. A checked card can't be argued with.
- **What it does:** the deck rules live as cards in a "deck" zone of Verax's bank (post caps and bases by size, the 4x4 max height, guard post bolts and spacing, baluster spacing, handrail brackets per flight, framing depth, stock lengths), and I OK each one. JobSite asks Verax for them over the phone's own local connection. It gets only checked cards unless it asks for unchecked ones by name, and its plain-code deck check uses those values. When Verax is off, it uses its built-in values. JobSite may suggest a card it was missing, but that card only goes to my OK pile. Its AI requests can also ask for team mode, so my checked cards go in with the prompt. Rules that compare cards (a 4x4 over its max height becomes a 6x6; a cap must fit its post; balusters must keep a 4-inch ball out) are doubt checks.
- **Research name:** tool use / function calling (the AI calls a lookup instead of guessing); retrieval-augmented generation; a knowledge base served to other programs; rule-based checks on model output.
- **Key papers:**
  - Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools*, 2023. https://arxiv.org/abs/2302.04761
  - Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, 2020. https://arxiv.org/abs/2005.11401
- **How mine differs:** the facts are cards I checked myself, and the app that asks can't write to the bank. The model never makes the number; plain code reads it off the card.

### 38. The scratchpad
- **Built:** 21 Dec 2026 (field-brain app PR 210).
- **Why:** I asked if it makes sense for Verax to write its own text file and do the work in it, the way Claude runs tests before saying code works. A talker that does sums in its head can get a step wrong and still sound sure.
- **What it does:** for a word problem, the talker writes short lines instead of an answer: numbers from the question, facts from tiny's bank, sums, checks, then the answer with a slot for each worked number. The hands run every line exactly. A number that isn't in the question, a made-up conversion, a sum nobody worked or a check that fails sends the pad back once with the reason. If it still fails, Verax says what didn't check out and gives no answer. The file is kept beside the reply so you can read the work.
- **Result (off the phone, 14 builder word problems):** Qwen3 4B got 13 right and 0 wrong on the pad, and held back 1. Answering plainly it got 13 right and 1 wrong, and the one it got wrong was the one the pad held back. The pad was about twice as fast. The smaller Qwen3 1.7B couldn't keep to the lines (5 right, 4 wrong), so the app only uses the pad with talkers of 2 GB or more.
- **Research name:** scratchpads for intermediate computation; program-aided language models (the model writes the steps, a program does the math); tool use with checking.
- **Key papers:**
  - Nye et al., *Show Your Work: Scratchpads for Intermediate Computation with Language Models*, 2021. https://arxiv.org/abs/2112.00114
  - Gao et al., *PAL: Program-aided Language Models*, 2022. https://arxiv.org/abs/2211.10435
  - Chen et al., *Program of Thoughts Prompting*, 2022. https://arxiv.org/abs/2211.12588
- **How mine differs:** the steps are plain lines a builder can read, not Python, and they're checked against the question itself and a hand-checked fact bank: a number that came from nowhere is refused, not just computed. When the checks fail, Verax gives no answer rather than a guess.

### 39. Rules I change by talking, and a blueprint from the plan
- **Built:** 21 Dec 2026 (field-brain app PR 213, JobSite Quote PR 66).
- **Why:** JobSite's deck takeoff had one set of numbers, but a wood deck, a composite deck and a cable railing each need different ones (joist spacing, stringer spacing, post spacing). I wanted to change them from the job's chat in Verax, not dig through code. And since Verax already draws with its CAD hands, the deck plan should turn into a blueprint.
- **What it does:** in a job's chat I can type a rule like "composite decking needs 12 in joist spacing". Plain code (no model) turns it into a card and shows it with a "Send to OK pile" button. A sentence only becomes a card when it names a thing, a kind of rule JobSite uses, and a value. If something is missing it asks, like "which decking?". Each card waits for my OK, and JobSite uses it once it's checked. Each job also has starter rule sets for every decking and railing type. In JobSite, the deck check offers "Build a blueprint". Verax draws the whole deck on one sheet: each level's framing from above, the posts, the guard posts and the stairs. The post counts are the same ones the quote prices.
- **Research name:** semantic parsing (turning a sentence into a structured rule); human-in-the-loop editing of a knowledge base; procedural or parametric drawing (a drawing made from numbers by fixed rules).
- **Key papers:**
  - Zelle and Mooney, *Learning to Parse Database Queries Using Inductive Logic Programming*, AAAI 1996.
  - Amershi et al., *Power to the People: The Role of Humans in Interactive Machine Learning*, AI Magazine, 2014.
  - Müller et al., *Procedural Modeling of Buildings*, SIGGRAPH 2006.
- **How mine differs:** nothing I say changes a number by itself. It becomes a card I OK, and the takeoff, the check and the drawing all read the same checked cards. The parser is plain rules with a short list of kinds, so it would rather ask than guess.

### 40-43. Crescen (24-29 Dec 2026)
- **Built:** 24-29 Dec 2026, in the cloud and on my Kaggle account. The record is [crescen.md](crescen.md). The code is private for now.
- **What came out:** Crescen's way of adding a skill kept old skills best of every method in three Kaggle runs, beating replay, EWC and LoRA, and a plain brain of the same stored size. The sealed box gave 4 wrong answers against 56 when the facts were kept in the weights, edits moved nothing else, and the box unzips whole. Dreaming kept the first language but not recent, light skills.
- **Key papers:**
  - Shazeer et al., *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer*, 2017. https://arxiv.org/abs/1701.06538
  - Chen et al., *Lifelong Language Pretraining with Distribution-Specialized Experts*, 2023. https://arxiv.org/abs/2305.12281
  - Rusu et al., *Progressive Neural Networks*, 2016. https://arxiv.org/abs/1606.04671
  - Shin et al., *Continual Learning with Deep Generative Replay*, 2017. https://arxiv.org/abs/1705.08690
  - Lample et al., *Large Memory Layers with Product Keys*, 2019. https://arxiv.org/abs/1907.05242
  - Kirkpatrick et al., *Overcoming catastrophic forgetting in neural networks* (EWC), 2017. https://arxiv.org/abs/1612.00796
  - Frantar et al., *GPTQ*, 2022. https://arxiv.org/abs/2210.17323
- **How mine differs:** the new skill gets a copied voice while the old parts move slowly, instead of a frozen base or a blank expert. The facts sit in an exact, sealed box that the brain only makes keys for, so a fact can't come out half-remembered, an edit can't move other answers, and the box can be read back out whole.

## Adding a new idea

When a new idea gets built, add a row to the table and a short section with: my name for it, the date built (commit or PR), what it does in one line, the research name, the key paper with a link, and the honest "found it on my own" mark. Update "Last updated" at the top.
