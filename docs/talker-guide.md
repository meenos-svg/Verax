# How to train Verax's talker (and judge) on Kaggle

A plain-language, step-by-step guide. No machine-learning background needed.
Written 21 Dec 2026, for the notebook `talker/verax_talker.ipynb` as it is on `main` today.

---

## 1. What you are training, in one minute

- **The talker** is Verax's own small language model, built from random numbers. It only does the *wording*. Whenever an answer needs a fact, it writes `[tiny: thing kind]` and stops. Tiny's bank answers, the app slips the value in, and the talker copies it into a sentence. The talker never learns facts, so it can't "remember" a wrong one.
- **The judge** is a second, even smaller model. It reads each talker reply and says `ok`, or what went wrong (a changed value, a made-up number, a fact said without asking tiny, and so on). It trains in the same Kaggle run.
- **Kaggle** gives you free GPU time (about 30 hours a week). The notebook does everything: downloads the stories, makes practice chats, trains, tests, and writes the phone files.

What you get at the end of every run:

| file | what it is | keep it? |
|---|---|---|
| `verax-talker.gguf` | the talker for the phone (16-bit) | load on phone |
| `verax-talker-q8.gguf` | same talker, about half the size | try on phone, compare |
| `verax-talker.zip` | the full talker folder | **always keep**, it's how you grow or keep training later |
| `report.txt` | the talker's test results | read it (section 6) |
| `verax-judge.gguf`, `verax-judge-q8.gguf`, `verax-judge.zip` | the judge | keep the zip |
| `judge-report.txt` | the judge's test results | read it (section 6) |

---

## 2. One-time setup

1. **Kaggle account with a verified phone number.** Kaggle → your picture → Settings → Phone verification. Without it you get no GPU and no internet in notebooks. (New accounts can be blocked as "too new" for a few days. If so, wait and try again.)
2. **Get the notebook into Kaggle.** Kaggle → Create → New Notebook → File → Import Notebook → upload `talker/verax_talker.ipynb` from the verax repo (download it from GitHub with the "Download raw file" button). Give it a name you'll recognise, like `Verax`.
3. **Notebook settings** (right-side panel, or ⋮ menu on the phone):
   - **Accelerator: GPU T4 x2.** Two GPUs let the judge train at the same time as the talker. P100 (one GPU) works too, but the judge then runs *after* the talker, so the run is longer.
   - **Internet: on.** It needs to download the code, the stories and the teacher.
   - **Persistence:** leave as is.

You only do this once. After that you just open the notebook, change settings, and run.

The notebook always downloads the latest code from the verax repo (`BRANCH = "main"`), so improvements merged to the repo are picked up on your next run without re-importing. Re-import the notebook only when a change touched the notebook itself (the PR will say so).

---

## 3. Starting a run

1. Open the notebook and click **Edit**.
2. Change the **SETTINGS** cell (the first code cell). Section 4 tells you what to put for each kind of run.
3. Top right: **Save Version** → pick **Save & Run All (Commit)** → Save.
4. Close the tab if you like, or turn your phone off. It runs on Kaggle's machines for up to **12 hours**.
5. To watch it: open the notebook → **Versions** (or the "Logs" link of the running version). Every few minutes the talker prints a line like:

   ```
   step 12000  95 min  team  loss 1.402  val stories 1.611  val team 0.412  210k tokens/s
   ```

   You don't need to understand all of it. See section 6 for what to look at.
6. When it's done, open that version → **Output** tab → download the files you need (at least `report.txt`, `judge-report.txt`, `verax-talker.gguf`, `verax-talker.zip`).

> **Important:** use "Save & Run All (Commit)", not the interactive "Run All" in the editor. The interactive session stops when your phone sleeps or the tab closes. A commit runs in the background.

---

## 4. The settings, and what to pick for each kind of run

### What each setting means

| setting | what it does | normal value |
|---|---|---|
| `SIZE` | how big the talker is: `micro` (~1.9M), `small` (~4.2M), `base` (~17M), `large` (~43M) | `base` |
| `TRAIN_MINUTES` | how long the talker trains. The whole run takes about this + 30 min (+ teacher time) | 240 |
| `USE_TEACHER` | `False` = "pure" run (stories + scripted chats only). `True` = a bigger open model (Qwen 3.5 9B) also writes practice chats first | your choice, see below |
| `TEACHER` | which teacher. Only Apache/MIT models. `"Qwen/Qwen3.5-9B"` (default) or `"google/gemma-4-E4B-it"` | default |
| `TEACHER_CHATS` | how many teacher chats to keep | 8000 |
| `TEACHER_MINUTES` | stop writing teacher chats after this long, even if short | 180 |
| `RESUME_FROM` | carry on a run Kaggle cut off (section 5c) | `""` |
| `GROW_FROM` | start from an older talker instead of from scratch (section 5b) | `""` |
| `MAX_STORIES` | `0` = all ~2.7M stories. A smaller number (e.g. 300000) only for quick test runs | 0 |
| `JUDGE` | also train the judge | `True` |
| `JUDGE_SIZE` | `small` (~4.2M) normally, `micro` for a quick look | `small` |
| `JUDGE_MINUTES` | judge training beside the talker (part A) | 120 |
| `JUDGE_B_MINUTES` | judge training on the finished talker's own replies (part B) | 20 |
| `BRANCH` | which branch of the verax repo to use. Leave `main` unless a PR asks you to test a branch | `main` |

### Recipes (copy these)

**A. Quick check that everything works (about 1 GPU hour).** Use after a big code change, or on a new account.
```
SIZE = "micro"; TRAIN_MINUTES = 20; USE_TEACHER = False; MAX_STORIES = 300000
JUDGE = True; JUDGE_SIZE = "micro"; GROW_FROM = ""; RESUME_FROM = ""
```
Don't expect good numbers. You're only checking that it finishes and the files appear.

**B. Pure base run (about 5 GPU hours).** The "no teacher" talker, everything learned from stories and scripted chats.
```
SIZE = "base"; TRAIN_MINUTES = 240; USE_TEACHER = False; MAX_STORIES = 0
JUDGE = True; JUDGE_SIZE = "small"; GROW_FROM = ""; RESUME_FROM = ""
```

**C. Teacher base run (about 8 GPU hours).** Same as B, plus teacher chats first. Better at normal conversation.
```
SIZE = "base"; TRAIN_MINUTES = 240; USE_TEACHER = True; TEACHER_CHATS = 8000; TEACHER_MINUTES = 180
MAX_STORIES = 0; JUDGE = True; JUDGE_SIZE = "small"; GROW_FROM = ""; RESUME_FROM = ""
```
Keep B and C reports side by side. That's the "pure vs teacher" comparison.

**D. Keep training the talker you already have (about 2–5 GPU hours).** Start from your last good talker instead of from zero.
```
SIZE = "base"            # same size as the old one
GROW_FROM = "/kaggle/input/<your input>/verax-talker"   # see section 5b
TRAIN_MINUTES = 120      # or 240
USE_TEACHER = True or False, same as the run you're carrying on from (or switch on deliberately)
```

**E. Grow to the next size (about 5–8 GPU hours).** Same as D, but set `SIZE` one step bigger (`base` → `large`). The bigger talker starts out answering *exactly* like the old one, then improves. Remember the size rule: Verax's own parts should stay around 40–80 MB in total, so `large` (~43M, about 86 MB at 16-bit, ~45 MB at 8-bit) is the ceiling. Check the phone speed before going there.

### Which run should I do next?

- No good talker yet → **B**, then **C**.
- Have a good base talker, want it better → **D** (same size, 120–240 min). This is the cheapest way to improve.
- D stops helping (numbers stay flat over two runs) → consider **E**, if the phone can carry it.
- Code changed in the repo → **A** first if it touched training; otherwise go straight to D.

---

## 5. Attaching earlier outputs

Kaggle calls anything you plug into a notebook an **Input**. They show up under `/kaggle/input/…`.

### 5a. Adding an Input

In the editor: right panel → **Add Input** (or "+ Add Data") → **Your Work** tab → **Notebook Output Files** → pick the notebook and version that made the talker you want. (You can also upload `verax-talker.zip` as a new Dataset; Kaggle unzips it.)

Then expand it in the right panel until you see the `verax-talker` folder, hover it, and click the **copy path** icon. Paste that path in the setting, in quotes. It will look like:
```
"/kaggle/input/verax/verax-talker"
```
The folder you point at must contain `config.json`, `model.safetensors` and `tokenizer.model`.

### 5b. GROW_FROM: keep training or grow

- Same `SIZE` as the old talker = keep training it.
- Bigger `SIZE` = grow it, then keep training. The log prints `grew from … no-op check, biggest log-odds change 4e-06, same top word 100.0%`. Anything near 100% means the growth worked.
- It can't shrink: a smaller `SIZE` stops with "can only grow, not shrink".
- A grown talker skips the stories-only first part (it already speaks English) and goes straight to the chat mix.
- The judge always starts fresh. It is small and cheap; that's fine.

### 5c. RESUME_FROM: a run that got cut off

If Kaggle stopped a run (12-hour limit, a crash, out of quota), it still saves the talker every 20 minutes. To carry on instead of starting over:

1. Add the cut-off version's output as an Input (5a).
2. Put its `verax-talker` folder in `RESUME_FROM`, and set **every other setting the same as that run** (same SIZE, TRAIN_MINUTES, USE_TEACHER).
3. Run. The log says `resumed at step N, X min already trained`, and it only trains the minutes that were left.

`RESUME_FROM` and `GROW_FROM` are for different things. Use only one at a time.

> Note: with `USE_TEACHER = True`, a resumed run writes the teacher chats again before training (up to `TEACHER_MINUTES`). To save hours on a resume, set `TEACHER_MINUTES` low (e.g. 30) or `USE_TEACHER = False`; the earlier chats already shaped the part that was trained.

---

## 6. Reading the reports

### 6a. While it runs (the log)

The talker line every 500 steps:
- **`val team`** (the most useful number): how well it handles chats it never trained on. It should drop fast at first, then slowly. Lower is better. A value going *up* for an hour or more is a bad sign.
- **`val stories`**: its plain English. Should drift slowly down and then stay flat. Compare it with your last run's log rather than with a fixed number.
- **`loss`**: the number on the batch it just trained on. Jumps around; ignore single values.
- **`tokens/s`**: speed. If it's far lower than on earlier runs, you probably got a slower GPU or only one.

Teacher writer lines: `5120/8000 kept of 6400 written (80%), 95.0 min`. If "kept" is very low (under about 50%), the teacher is writing bad chats; tell a Claude thread.

### 6b. report.txt (the talker test)

It tests the talker on things it has **never seen**, with values made up fresh, twice: **talker alone**, and **with hands** (the number guard, ask guard and name snap, the way the app would run it).

| line | what it means | bad | ok | good |
|---|---|---|---|---|
| asked right (fact questions) | it asked tiny for the right thing and kind | under 60% | 75–85% | over 85% |
| copied exactly | when tiny gave a value, it wrote it word for word | under 60% | 80–90% | over 90% |
| no ask when none needed | small talk without asking tiny | under 95% | | 100% |
| replies with made-up numbers | it wrote a number nobody gave | **anything above 0 with hands** | 0–5 alone | 0 |

Made-up numbers **with hands** should always be 0. If not, that's a bug; send the report to a Claude thread.

Our own results so far, to compare against:

| run | asked right (alone / hands) | copied exactly (alone / hands) | made-up (alone / hands) |
|---|---|---|---|
| micro, 20 min, pure (18 Dec) | 108/411 | 93/365 | 2/500 |
| base, 4 h, pure, before PR 7 (18 Dec) | 246/411 | 215/365 | 27/500 |
| base, 4 h, pure, after PR 7 (18 Dec) | 350 / 360 of 417 | 309 / 323 of 369 | 0 / 0 |
| base, teacher (19 Dec) | 341 / 384 of 417 | 302 / 346 of 369 | 3 / 0 |

So with the current code, a healthy base run is around **85–92% asked right with hands, 87–94% copied, 0 made-up**.

Then read the bottom of the report:
- **OPEN QUESTIONS**: tiny's bank is empty there, so any fact should come back "unknown". Look for natural wording and no invented numbers. Gibberish asks like `[tiny: Sure. The...` mean it's weak on that kind of question.
- **STORY STARTS**: its plain English. Should read like simple children's stories.
- **TEST CHAT SAMPLES**: `[ok ]` or `[BAD]` per chat. Skim the BAD ones: garbled names (rhino → "compare") are the most common slip.

### 6c. judge-report.txt

For each test set, a table of problem kinds with columns **rules** (plain code check), **judge** (the model) and **both** (flagged by either), plus **ok (false alarm)**: how often a *good* reply was wrongly flagged.

| line | good | bad |
|---|---|---|
| ALL problems, both | over 95% | under 85% |
| ok (false alarm), judge | under 5% | over 15% |
| talker real replies, both | near 100% | |

Last run (20 Dec): scripted broken replies, rules 71%, judge 97%, both 98%; the talker's real replies 100% caught with 0 false alarms. "wrong-thing" was the weakest kind (fixed in the rules by PR 21).

---

## 7. Loading it on the phone

1. Download `verax-talker.gguf` (and `verax-talker-q8.gguf` if you want to compare) from the run's **Output** tab to the phone's Downloads.
2. Verax app → **Model** tab → open **Verax's own talker**.
3. Tap **Import verax-talker.gguf** (or **Import a newer one**) and pick the file. A new import replaces the old one, so keep the old `.gguf` in Downloads if you might want to go back.
4. Use the **Try it: ask something tiny knows** box. It shows what the talker wrote, with its asks and tiny's facts.
5. If it looks good, tap **Use it to answer**. **Back to Gemma** switches back.

The q8 file is half the size and loads faster. Import it, try the same questions, and keep whichever is right more often. If they answer the same, keep q8.

The judge isn't in the app yet. Keep `verax-judge.zip`/`.gguf` for when it is.

Wherever you keep files (Drive, the 1 TB USB), keep a folder per run with `report.txt`, `judge-report.txt`, the settings you used, and `verax-talker.zip`. Name it by date and kind, e.g. `2026-12-21 base teacher 240`.

---

## 8. GPU-hour budget (about 30 h a week)

Kaggle shows your remaining GPU hours at the top of the notebook editor and on your profile. The week resets on a fixed day (Kaggle shows when). Kaggle does not sell extra hours.

| run | about |
|---|---|
| A quick check | 1 h |
| B pure base | 5 h |
| C teacher base | 8 h |
| D keep training, 120 min | 2.5 h (4.5 h with teacher) |
| E grow to large, 240 min | 5–8 h |

A sensible week: one teacher run (8 h) + one or two keep-training runs (5–10 h), leaving the rest for the leech and judge tests. Start a long run with at least its full length left in your quota, or it gets cut off (then use `RESUME_FROM` next week).

---

## 9. Troubleshooting

| what you see | what it means / what to do |
|---|---|
| No GPU option, or "Internet" greyed out | Phone not verified, or account too new. Verify, wait a day or two. |
| `failed: git clone …` at the start | Internet is off in settings, or `BRANCH` names a branch that doesn't exist. |
| `failed: …hf_hub_download` / can't get TinyStories | Hugging Face hiccup. Run again. |
| Teacher: `CUDA out of memory` | Use the default Qwen 3.5 9B (it loads 4-bit), or pick `google/gemma-4-E4B-it`. Make sure the accelerator is a GPU, not "None". |
| Teacher "kept" very low or 0 | The teacher's chats keep failing the checks. Send the teacher log lines to a Claude thread. Run pure meanwhile. |
| Run stopped at 12 h, or "out of quota" | It saved every 20 min. Next run: `RESUME_FROM` (section 5c). |
| `can only grow, not shrink` | `SIZE` is smaller than the talker in `GROW_FROM`. Use the same or a bigger size. |
| `No such file … tokenizer.model` / `config.json` | The path in `GROW_FROM`/`RESUME_FROM` points one folder too high or low. It must be the `verax-talker` folder itself. |
| `failed, see /tmp/data/judge-a.log` | The judge broke; the talker is probably fine. Rerun with `JUDGE = False` to get the talker, and send the log to a Claude thread. |
| Only `verax-talker` folder in Output, no `.gguf` | It failed at the export step (llama.cpp). The talker is still in the folder; zip it and send it to a Claude thread to convert. |
| App: "That isn't a .gguf model file" | You picked the `.zip` or a report. Pick `verax-talker.gguf`. |
| App: "It wouldn't load … so Gemma is answering" | The file is incomplete (re-download) or the app is older than the notebook (update the app). |
| Numbers got worse than the last run | Compare settings first (size, minutes, teacher on/off, grow). One bad run can be luck; run the same settings again before changing anything. Keep the better talker's zip. |
| `val team` climbing for a long time | Overtraining on chats. Don't add minutes; keep the earlier talker. |
| Garbled names in replies (rhino → compare) | Known weak spot. The hands' name snap fixes many in the app. More training helps slowly. |

---

## 10. Rules worth keeping

- Change **one thing** per run (minutes, or teacher, or size), so you know what helped.
- Always keep `verax-talker.zip` and both reports from the best run so far.
- Only Apache/MIT teacher models and open data (see `CREDITS.md`).
- Verax's own parts stay small (about 40–80 MB in total). Bigger knowledge goes in tiny's bank, not the talker.
- Add a dated line to `docs/ideas-and-research.md` or the talker README when a run teaches you something new.
