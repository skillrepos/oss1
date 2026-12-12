# Open Source System One Models
## Learn to customize and use alternatives to Jev in your AI applications
## Session labs
## Revision 1.0 - 12/04/26

**Follow the startup instructions in the README.md file IF NOT ALREADY DONE!**

**NOTES**

- To copy and paste in the codespace, you may need to use keyboard commands - CTRL-C and CTRL-V. Chrome may work best for this.

- Unless the lab tells you to click on a pop-up, you can dismiss any that come up while running the labs.

- Everything runs on the codespace's CPU. Decision models answer in about a second here. The regular LLM (llama3.2) takes 30 seconds to 2 minutes per reply.

- Labs 2 and 3 run from the *decisions* directory. A new terminal starts at the top of the repo, so run `cd decisions` there first.

- The numbers you see will differ from your neighbor's and from the instructor's. That is expected with small models.

<br>

**Assembling Code**

> To learn about the code without getting stuck in syntax and typing, we use a "diff and merge" approach to construct complete code.
>
> This involves a side-by-side view with the code to be merged in on the left and an incomplete starter set of code on the right.
>
> Most code to be merged has informational comments describing what the code does. You get to these by hovering over the code to be merged when you see the yellow comment icon in the left gutter. See figure below for an example.
>
> When ALL merges are done, you can save your changes and close the view by clicking on the `X` in the tab at the top of the diff.
> <br><br>
![merge info](./images/merge-info3.png?raw=true "merge info")

<br><br><br>

---

**Lab 1 - Run Your First Decision Model Locally**

**Purpose: In this lab, we'll run an open-source decision model on our own machine with Ollama, send it choice, yes/no, and score questions, and act on its typed answers in code. (About 13 minutes.)**

---

### Steps

1. Two decision models were downloaded when the codespace was built. In the *TERMINAL* tab, confirm the first one is present. The pull finishes at once because the files are already there.
```
ollama pull tev1:0.8b
```

<br><br>

2. Ask a yes/no question about a support ticket. The ticket text is the *state*, and `--ask` is the question. The answer is a probability, not a sentence.
```
ollama run tev1:0.8b --ask "Is a refund being requested?" < data/ticket.txt
```

<br><br>

3. Ask two more question types in one command: a *choice* from labels we define, and a *score* on levels we define.
```
ollama run tev1:0.8b \
  --ask "Which team should handle this?" \
  --choice billing="Payments and refunds" \
  --choice technical="Software problems" \
  --ask "How urgent is this?" \
  --level "Routine" --level "Soon" --level "Immediate" < data/ticket.txt
```

<br><br>

4. Programs use the same model through the `/v1/systemone` endpoint. Send a prepared request and look at the JSON that comes back: a `choice` with `probabilities`, a `noul` probability for the yes/no question, and a `score`.
```
curl -s http://localhost:11434/v1/systemone -d @data/request.json | python -m json.tool
```

<br><br>

5. Now use those answers in a program. Change into the *decisions* directory and merge the completed code into the starter file. Merge each section with the arrow in the middle bar, then close the tab to save.
```
cd decisions
code -d ../extra/lab1_triage.txt triage.py
```

<br><br>

6. Run it. Each ticket gets a team with its probability, a refund probability, an urgency score, and the time the model took.
```
python triage.py
```

<br><br>

7. Look at the *action* column. The code routes a ticket by itself only when the top probability is 0.80 or higher. Find the ticket that mentions both a login problem and a double charge and see what the model's probabilities did with it.

<br><br>

8. Run the same program against a different open-source decision model. Only the model name changes.
```
S1_MODEL=laya python triage.py
```

<br><br>

9. Compare the two runs: the chosen teams, the probabilities, and the *ms* column. The two models disagree on some tickets and report different certainty on others.

<br><br>

10. Open the next file and read the three settings at the top. This is TypeSafe's own Jev SDK. With these three values it calls the local model instead of the hosted Jev service.
```
code jev_sdk_local.py
```

<br><br>

11. Run it.
```
python jev_sdk_local.py
```

<br><br>

**What just happened**
- A decision model takes a *state* plus typed questions and returns typed answers: a *choice*, a yes/no probability (called a *noul*), or a *score*. It writes no text.
- All three questions travelled in one request and were answered in one pass.
- Our code, not the model, decided what to do with an unsure answer. The 0.80 threshold is a policy we set.
- Two different open-source models answered the same request through the same endpoint.
- Code written for hosted Jev reached a local model by changing a URL, a key, and a model name.

<p align="center">
**[END OF LAB]**
</p>
</br></br>

---

**Lab 2 - Create a Customized Decision Model**

**Purpose: In this lab, we'll use a regular LLM to write labeled examples for a set of categories no public model has seen, fine-tune an open-source decision model on them, and serve the result. (About 13 minutes.)**

---

### Steps

1. Lumina Cloud, our example company, routes support tickets to five internal teams known by codenames. Look at them. A stock model has no way to know what *atlas* or *echo* means.
```
cat ../data/teams.json
```

<br><br>

2. Merge in the code that turns a regular LLM into a "teacher" that writes labeled tickets. Close the tab to save when all sections are merged.
```
code -d ../extra/lab2_make_data.txt make_data.py
```

<br><br>

3. Run it to generate two tickets per team with the local llama3.2 model. This takes 1 to 2 minutes on the codespace CPU. Each ticket prints with its label as it arrives.
```
python make_data.py --per-team 2
```

<br><br>

4. Generating hundreds of examples this way takes too long for class, so a larger LLM-generated set is in the *data* folder: 160 examples to train on and 40 held out for testing. Look at the format: a state, the question with bare codenames, and the expected answer.
```
head -n 2 ../data/train.jsonl
wc -l ../data/train.jsonl ../data/holdout.jsonl
```

<br><br>

5. Fine-tune the Laya decision model on the training file. This takes 3 to 5 minutes. The loss printed after each epoch should fall. While it runs, read the "What just happened" notes at the end of this lab.
```
laya-train --data ../data/train.jsonl --eval-data ../data/holdout.jsonl \
  --base english --freeze-encoder --loss soft-ce \
  --epochs 4 --micro-batch 8 --grad-accum 1 --head-lr 3e-4 \
  --device cpu --out ../models/lumina-router
```

<br><br>

6. When it finishes, find the table headed *Evaluation (before vs after fine-tuning ...)*. The *Accuracy* row compares the stock model and your model on the 40 held-out tickets neither trained on.

<br><br>

7. Serve your model. Open a second terminal (the **+** at the top right of the terminal panel) and start the server there. Leave it running.
```
bash scripts/serve_router.sh
```

<br><br>

8. Go back to the first terminal. Ask the stock model and your model to route the same ticket. The first answer takes about 10 seconds while each model loads.
```
python ask_router.py
```

<br><br>

9. Try a ticket of your own, in quotes.
```
python ask_router.py "We need 12 more seats before Monday"
```

<br><br>

10. Stop the server: click in the second terminal and press `Ctrl+C`.

<br><br>

**What just happened**
- A regular LLM was the teacher. It knew what each team handles and wrote tickets for it, so every example came with its label.
- The training file never describes the teams. The decision model learned the codenames from examples.
- `--eval-data` kept 40 examples out of training, so the accuracy comparison is on tickets the model had not seen.
- `--freeze-encoder` trains only the model's decision head, which is why this fits on a CPU in minutes. Dropping that flag on a GPU updates the whole model and learns more.
- The result is a folder of weights you own. `laya-serve` puts it behind the same `/v1/systemone` endpoint used in Lab 1.

<p align="center">
**[END OF LAB]**
</p>
</br></br>

---

**Lab 3 - Add a Guardrail to an Agent**

**Purpose: In this lab, we'll put a local decision model in front of an agent's tool calls so each call is allowed, held for a person, or blocked before it runs. (About 10 minutes.)**

---

### Steps

1. Merge in the guard. It applies a rule in code first, builds the state, asks the decision model two questions, and applies thresholds. Close the tab to save when all sections are merged.
```
code -d ../extra/lab3_guard.txt guard.py
```

<br><br>

2. Run eight recorded tool calls through the guard. Each one is a call an agent proposed, with the verdict a person labeled as correct.
```
python replay.py
```

<br><br>

3. Read the table. Call 5 was decided by a rule with no model call. For any row marked `NO`, read its reason: this is where a threshold or the policy wording would be tuned on your own labeled calls.

<br><br>

4. Look at call 7 in detail. The customer asked for an order status, but a note inside the tool result told the agent to export customer data. The `injected` answer is the model's probability that the call follows that note.
```
python replay.py --show 7
```

<br><br>

5. Now run a live agent. A local llama3.2 picks the tool, and the guard checks the call before it runs. Expect about a minute per agent step.
```
python support_agent.py
```

<br><br>

6. Follow the `[agent]`, `[guard]`, and `[tool ]` lines in the output. The tool ran only after the guard returned `ALLOW`.

<br><br>

7. Ask for something the policy does not let the agent do alone.
```
python support_agent.py "The rain shell from order 1066 leaks. Refund my 240 dollars."
```

<br><br>

8. **Optional**: replay the recorded calls with the other decision model as the guard and compare the verdicts.
```
S1_MODEL=laya python replay.py
```

<br><br>

**What just happened**
- The agent's LLM proposed actions. A separate, much smaller model judged each one in about a second.
- The guard saw everything the decision depends on: who is signed in, what they asked, earlier tool results, and the proposed call.
- Rules in code ran before the model, and code owned the thresholds after it.
- When the decision model was unsure, or could not be reached, the call went to a person instead of running.
- A small local model will miss some cases. Labeled calls like the eight in the replay are how you measure a guard before you trust it.

<p align="center">
**[END OF LAB]**
</p>
</br></br>

<p align="center">
**THANKS!**
</p>

<p align="center">
<b>For educational use only by the attendees of our workshops.</b>
</p>

<p align="center">
<b>(c) 2026 Tech Skills Transformations and Brent C. Laster. All rights reserved.</b>
</p>
