# Crescen: a crew brain built from scratch (24-29 Dec 2026)

**Author:** meenos-svg. Built and tested with Claude (Anthropic) as the coding assistant. Cloud runs used 4 CPU cores. The
Kaggle runs were on my own account (one T4 GPU).
**Code:** kept private for now. This page is the dated record of what was tried and what came out.

Crescen is a fresh start, with none of the old Verax parts. It's a small "crew" brain. Each layer has 8 voices, and a
door opens the 2 that fit each word. So it stores more weights than it uses on any one word. All scores are bits per
letter on text it never trained on, and lower is better.

## 1. First rounds (small, cloud CPU, 24-26 Dec)
- **Crew vs plain**, at the same work per word: crew 0.937 vs plain 0.943 on kids' stories, a hair better. "Pressing"
  common word runs together only made text 5% shorter and didn't help (0.950). I cut it.
- **Voices sorted themselves** without being told to: one took punctuation, others took action words, names and
  pronouns, and describing words.
- **Clean textbook text vs raw internet text:** the internet-fed brain scored better on Wikipedia (2.44 vs 2.56). The
  textbook-fed one wrote smooth, empty fluff. (The textbook set was AI-written, so this wasn't a fully fair test.)
- **"Packed dirt"** (my name for a hard-trained brain that learns new things worse; research name: loss of plasticity).
  I saw only a faint first sign by 6,000 steps. Later brains still ended best, but they learned a little less per lesson
  and forgot a little more.
- **Growing the brain wider** with an exact no-op start worked, but it didn't pay on 4 cores. Reading more beat having
  more room.
- **Damage:** it degrades gently and then falls off a cliff. Squashing to 4 bits is nearly free, and 2 bits breaks it.
- **Self-hiring:** when text looks new (judged by which voices it uses, plus how surprised the brain is), it adds a voice
  by itself. In the end it hired exactly German, French and Spanish, with no false hires.

## 2. Crescen's way of adding a skill
Copy the busiest voice in each layer for the new skill. Let the old parts move at 1/10 speed ("thaw"), and mix a quarter
of old text into every batch. In the first test this beat both a blank new voice and freezing the old parts. Thawing
forgot less than freezing (0.14 vs 0.25).

## 3. Against the public methods (small cloud size, then Kaggle at about 4x)
Retention test: learn three new things one after another, then check everything. The number is the average of all four,
lower is better.

| Way | Cloud, languages | Kaggle seed 0, languages | Kaggle seed 2, languages | Kaggle, English skills (math, code, chat) |
|---|---|---|---|---|
| Crescen's way | 2.28 | **1.58** | **1.60** | **1.156** |
| Plain brain + replay (public) | 2.27 | 1.64 | 1.66 | 1.212 |
| Big plain (same 80M stored, all used every word) + replay | | | | 1.161 |
| Plain + EWC 0.1 + replay (public) | 2.30 | 1.87 | 1.88 | 1.273 |
| Plain + LoRA + replay (public) | 2.58 | 1.90 | 1.92 | 1.297 |
| No protection | 2.71-2.75 | 2.17-2.23 | 2.21-2.26 | 1.35-1.37 |

- At small size it was a tie. At 4x size Crescen's way won, and a second seed gave the same order. Crescen kept its first
  language best by far: English slipped about 0.02, against about 0.15 with replay.
- The big plain brain does about 2.7 times the work per word. It is a better base brain (Wikipedia 1.48 vs 1.52), and
  Crescen still edged it on retention.
- The catch: Crescen's way adds one voice per new skill.
- **Squashing:** the public methods (GPTQ, groups of 64) make 4 bits cost about 0.5-0.7% for every brain. Crescen holds
  up a little better at 3 bits (3.1-3.5% vs 3.8-4.4% for plain).

## 4. Dreaming instead of keeping old text (cloud, 28 Dec)
My idea was to keep knowledge as structure, not as a stored copy, and rebuild from that. Test: throw away the old text.
Before each lesson, the brain writes 512 passages of its own and practices on those.
- With no stored text, Crescen kept English at 1.77. With real stored text it got 1.72. The plain brain *with* real
  stored text got 2.11.
- Recently and lightly learned skills didn't survive. It dreams almost only in its first language. Starting dreams
  from a few cue words didn't fix that (2.43 vs 2.44).

## 5. The sealed fact box inside the brain (28 Dec)
My idea: facts sealed in a box inside the brain. The brain only makes the key, a wrong key gets nothing, edits are
unpack, change and reseal, and the whole box can be pulled back out like a zip file.
- The box is the fact list squeezed with zlib, plus a checksum. The keys are a hash of the names, so no keys are stored.
  Crescen's last layer makes a 48-bit key. If the key isn't sure, it can try flipping its least-sure bits, and the box's
  exact check decides whether any of those opens.
- Facts: 1,231 Wikidata facts. Tests: 346 questions, of which 105 have no answer on file.

| Kaggle size | Right (of 241) | Wrong | Quiet when no answer (of 105) | Made something up |
|---|---|---|---|---|
| Sealed box | 175 | **4** | **91** | 14 |
| Same facts learned in the weights | 184 | 56 | 13 | 92 |

- **Editing 20 facts:** in the box it took 0.015 seconds, needed no training, and changed **0** of the 520 other
  answers. Retraining the weights changed 126 to 311 of them.
- **Zip:** the box is 10,518 bytes, against 31,919 for the plain list. It unzips back to all 1,231 facts exactly, and a
  flipped byte gets caught.
- **Weak spot:** the key maker on new wordings and typos. More training wordings took new wordings from 5 of 60 at
  small size to 39 of 60 at Kaggle size.

## 6. Teaching it to talk (in progress)
The talk notebook raises Crescen longer, then teaches it conversation Crescen's way, using human-written chats
(OpenAssistant, Dolly). The sealed box answers fact questions. The first try ran without a GPU and was stopped by Kaggle,
so the notebook now refuses to start without one. Results go here when they're in.

## Data used
FineWeb (ODC-By), Wikipedia (CC BY-SA), TinyStories (CDLA-Sharing), Cosmopedia (Apache 2.0), Orca-Math (MIT), codeparrot
Python files under MIT/Apache/BSD/ISC only, OpenAssistant OASST1 (Apache 2.0), Databricks Dolly 15k (CC BY-SA 3.0),
Wikidata (CC0). See [CREDITS.md](../CREDITS.md).
