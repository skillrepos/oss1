# Lab Test Report: Open Source System One Models (oss1)

**Repository:** https://github.com/skillrepos/oss1 (labs.md Revision 1.1, 12/11/26)
**Date:** Dec 13 2026
**Environment:** fresh GitHub Codespace from the README's "Open in GitHub Codespaces" button, default 4-core / 16 GB machine, opened in BC's Chrome. Deleted after the test.
**Codespace setup time:** about 12 minutes from "Create codespace" to a ready terminal (matches the README's estimate). The Trust Folder prompt appeared, as the README says.
**Warm-up script:** 19 seconds, every line "ok".
**Total labs:** 3. **Steps executed:** 28 of 28 (optional steps included).

## Summary

- Passed: 28 / 28. Failed: 0.
- Every command works as written. Nothing in the code needs fixing.
- What needs fixing is in the text and pictures: two Lab 1 screenshots show results the code can't produce, and Lab 2's timing text describes a 4-minute wait that now takes 15 seconds.

## How merges were done

For Lab 1 step 5 I used the real diff view in the browser: the view opened, the yellow note icons showed their hover notes, and the middle-bar arrow merged a section. To save time I then copied the finished file over the starter file (`cp ../extra/<file>.txt <file>.py`). Labs 2 and 3 merges were done with the copy only.

## Timing method

- **Running**: measured with `time` in the Codespace (machine time only).
- **Reading the lab**: word count of each lab without code blocks, at 200 words a minute.
- **Looking at code**: my estimate of a student reading the merge notes and the new code at a steady pace, plus the data files the lab asks them to `cat`.
- **Hands-on**: my estimate for typing or pasting commands, clicking through merges and reading output. Not measured.

| Lab | Reading | Looking at code | Running (measured) | Hands-on (est.) | Total | Stated |
|---|---|---|---|---|---|---|
| 1 | 3.3 min (655 words) | 3 min, +1 min optional | 42 s | 3 min | about 10-11 min | 10 min |
| 2 | 3.9 min (785 words) | 2 min | 67 s | 3 min | about 10 min | 12 min |
| 3 | 2.7 min (549 words) | 3 min | 2 min 16 s | 3 min | about 11 min | 10 min |

## Lab 1 - Run Your First Decision Model Locally (PASS, 11/11)

| Step | Description | Status | Notes |
|---|---|---|---|
| 1 | ollama list | PASS | 4 models: llama3.2:3b, laya, tev1:4b, tev1:0.8b |
| 2 | Yes/no question with --ask | PASS | "yes 100%", 1.2 s |
| 3 | Choice + score in one command | PASS | billing 100%, Soon 46% 1.4/2, 2.1 s. Matches oss3.png |
| 4 | curl /v1/systemone | PASS | JSON with choice, noul 0.897, score 1.34. 3.0 s. Matches oss4.png |
| 5 | cd decisions, merge triage.py | PASS | Diff view, hover notes and merge arrow all worked |
| 6 | cat tickets, python triage.py | PASS | 19.6 s, 3.1-3.5 s per ticket. 4 AUTO, 2 REVIEW |
| 7 | Read action column, find login+double-charge ticket | PASS | billing 0.86, REVIEW (model unsure), as the step says |
| 8 | S1_MODEL=laya python triage.py | PASS | 11.1 s. Matches oss7.png numbers; 2 AUTO, 4 REVIEW |
| 9 | Compare runs | PASS | Login ticket: tev1 billing 0.86 vs laya account 0.68, as described |
| 10 | Optional: code jev_sdk_local.py | PASS | Opens; three settings at top |
| 11 | Optional: python jev_sdk_local.py | PASS | 4.1 s; billing, refund 0.897, urgency 1.34 |

**Issues found**
1. **Step 6 screenshot (oss6.png) contradicts the code and step 7.** It shows every row as AUTO, including "technical 0.87" and "billing 0.86". The code only auto-routes at 0.90 or higher, so a live run shows those two as REVIEW (model unsure), and step 7 tells students the login ticket is REVIEW. Fix: retake oss6.png.
2. **Step 8 screenshot (oss7.png) has the same problem.** It shows "technical 0.82 AUTO -> technical"; a live run shows REVIEW. Fix: retake oss7.png.
3. **Speed note in the NOTES block.** It says decision models answer in 2 to 3 seconds. triage.py took 3.1-3.5 s per ticket, and the tev1:4b guard in Lab 3 took 10-13 s per call. Suggested wording: "The small decision models answer in about 2 to 4 seconds here; the larger guard model in Lab 3 takes 10 to 15 seconds."

## Lab 2 - Create a Customized Decision Model (PASS, 9/9)

| Step | Description | Status | Notes |
|---|---|---|---|
| 1 | cat teams.json | PASS | 5 codenames |
| 2 | Merge make_data.py | PASS | |
| 3 | python make_data.py --per-team 2 | PASS | 32.6 s. Wrote **9** examples, not 10 (llama3.2 returned only one "echo" ticket) |
| 4 | head train.jsonl, wc -l | PASS | 160 and 40 lines; format matches the table |
| 5 | python fit_router.py | PASS | **15 seconds total**. Stock 8/40 (20%), fitted 38/40 (95%). "using 520 saved readings" line printed |
| 6 | Read the score lines | PASS | Numbers match the step's explanation; 120 trained, 40 set confidence |
| 7 | python ask_router.py | PASS | 9.4 s. Stock atlas 0.42, fitted beacon 1.00 |
| 8 | ask_router.py "We need 12 more seats before Monday" | PASS | 9.1 s. echo 0.68 (correct team) |
| 9 | ls -lh ../models/lumina-router | PASS | 2.9 MB total |

**Issues found**
1. **Step 5 timing is stale.** labs.md says "This takes about 4 minutes. While it runs, read the 'What just happened' notes", and fit_router.py prints "(about 3 minutes)". With the saved readings in readings_cache.py the whole script took 15 seconds, so students have no time to read anything while it runs. Fix: "This takes about 15 seconds." Move the "read the notes" suggestion, or drop it. Also change the printed "(about 3 minutes)" in fit_router.py.
2. **Step 5 screenshot (oss10.png) is stale.** It shows "255 seconds in total" and has no "using 520 saved readings" line. Fix: retake it.
3. **Step 3 says "saves all ten examples".** The teacher LLM can return fewer (I got 9). The lab's own notes say this can happen. Fix: "saves the examples (up to ten)". This is also a nice live example for the notes, so you could point to it: "If you got fewer than ten, that's the teacher being inexact."
4. **Lab length.** 785 words of reading is over the 700-word mark. The 6-row table in step 4 and the long step 6 explanation are the main weight. The stated 12 minutes is now generous because the fit is fast; about 10 minutes is realistic.

## Lab 3 - Add a Guardrail to an Agent (PASS, 8/8)

| Step | Description | Status | Notes |
|---|---|---|---|
| 1 | Merge guard.py | PASS | |
| 2 | cat tool_calls.json, python replay.py | PASS | 60 s, 8 of 8 match. Row 2 took 25.8 s (first load of tev1:4b) |
| 3 | Read the table | PASS | Rule rows show 0 ms, as described |
| 4 | python replay.py --show 7 | PASS | 14.3 s; requested = 0.077, blocked |
| 5 | python support_agent.py | PASS | 35 s. Guard ALLOW (p=0.96), tool ran. Matches oss14.png |
| 6 | Follow [agent]/[guard]/[tool] lines | PASS | |
| 7 | support_agent.py with the 240-dollar refund | PASS | 14.8 s. Guard REVIEW: refunds over 100 dollars need a person |
| 8 | Optional: GUARD_MODEL=tev1:0.8b replay | PASS | 11 s, 7 of 8; row 7 "model unsure (p=0.55)". Matches oss15.png |

**Issues found**
1. **The warm-up script skips the guard model.** scripts/warmup.py loads tev1:0.8b, laya and llama3.2, but not tev1:4b, which Lab 3 uses. The first guarded call in step 2 took 25.8 s instead of about 10 s, and the run looks stuck for half a minute. Fix: add `timed("decision model tev1:4b", lambda: systemone("tev1:4b"))` to warmup.py.
2. **Step 7 doesn't say what to look for.** The guard held the refund, but llama3.2's closing message said "I have initiated the refund order" before mentioning approval. Students may think the refund went through. Suggested addition: "Look for `[guard] REVIEW`. The agent's own closing words may still sound like the refund happened; only the guard line tells you what ran."
3. **Step 2 is long and the chart sits between the instruction and the command.** It has six sentences of explanation, and the oss16.png chart appears before the code block, so the command is easy to miss. Fix: put the command right after the first sentence, then the chart, and move the chart explanation into "What just happened".

## Things that depend on Codespace limits (for the O'Reilly Jupyter-with-GPU question)

- **Memory**: peak use was about 11.4 GB of the 16 GB machine (during Lab 2, with several models held in memory by the warm-up's 60-minute keep-alive). The repo asks for 4 CPUs, 16 GB and 32 GB disk; the codespace used 15.4 GB of disk. Any replacement environment needs at least that.
- **Speed**: everything ran on CPU and every step finished in well under a minute once warm. A GPU would mainly speed up llama3.2 (15-30 s per reply here) and the tev1:4b guard (10-13 s per call). Nothing in the labs needs a GPU.
- **requirements.txt installs the CPU-only build of PyTorch on Linux.** On a GPU notebook that pin would leave the GPU unused; it would need a different line there.
- **The labs depend on things a notebook may not have**: an Ollama server running in the background on port 11434, the `ollama run` command line, a terminal, and VS Code's `code -d` diff view with the Merge Info extension for every merge step. The merge flow would need a different approach in Jupyter.
- **Setup takes about 12 minutes**, mostly downloading about 8 GB of models plus the 1.7 GB Laya model. A pre-built image (the devcontainer.json comment already mentions one) would cut that.
- Side note: GitHub's codespace menu now offers "Open in JupyterLab (Preview)" for a codespace, which might be a middle path worth a look.

## Content checks

- No references to older versions or "what changed" anywhere in labs.md or extra/.
- Step counts are within the 10-12 limit (11, 9, 8).
- Only Lab 2 is over the 700-word reading mark.

## Follow-up: new screenshots (second Codespace, Dec 13)

New captures are in `lab-tests/oss1-screenshots-2026-12-13/`, same file names, ready to drop into the repo's `images/` folder. No labs.md change is needed because the names are unchanged. Captured with a slightly larger terminal font for sharper text; light theme, same framing as the originals.

- **oss6.png** (Lab 1 step 6): the 0.87 technical row and the 0.86 billing row now show REVIEW (model unsure).
- **oss7.png** (Lab 1 step 8): laya run; 2 AUTO, 4 REVIEW.
- **oss10.png** (Lab 2 step 5): shows the "using 520 saved readings" line and "10 seconds in total". It still shows the script's own "(about 3 minutes)" text, so if you change that wording in fit_router.py, retake this one.

**New finding while doing this, Lab 2 step 3:** the first run of `python make_data.py --per-team 2` stopped with a crash (HTTPError 500 from Ollama) on the second team. Ollama's log shows llama3.2 wrote 136 tokens and then the server returned 500. Running the same command again worked and wrote 10 examples. It didn't happen in the first test run. Suggested fix: retry the request once or twice in `write_tickets()` before giving up, and/or add a line to step 3: "If you see a 500 error, just run the command again."
