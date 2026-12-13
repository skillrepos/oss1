# Open Source System One Models
## Learn to customize and use alternatives to Jev in your AI applications
## Session labs
## Revision 1.1 - 12/11/26

**Follow the startup instructions in the README.md file IF NOT ALREADY DONE!**

**NOTES**

- To copy and paste in the codespace, you may need to use keyboard commands - CTRL-C and CTRL-V. Chrome may work best for this.

- Unless the lab tells you to click on a pop-up, you can dismiss any that come up while running the labs.

- Everything runs on the codespace's CPU. Decision models answer in 2 to 3 seconds here. The regular LLM (llama3.2) takes 30 seconds to 2 minutes per reply.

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

**Purpose: In this lab, we'll run an open-source decision model on our own machine with Ollama, send it choice, yes/no, and score questions, and act on its typed answers in code. (About 10 minutes.)**

---

### Steps

1. Four models were downloaded when the codespace was built. In the *TERMINAL* tab, list them:
```
ollama list
```
Three are **decision models**: `tev1:0.8b` (the small one we'll use most), `tev1:4b` (a larger version we'll use as a guard in Lab 3) and `laya` (a decision model from a different maker, which we'll compare at the end of this lab). The fourth, `llama3.2:3b`, is a **regular LLM** that writes sentences. Notice the sizes: the decision models are small enough to answer in a few seconds on a CPU.

<br><br>

2. Ask a yes/no question about the support ticket in *data/ticket.txt*. The ticket text is the *state*, and `--ask` is the question. The answer is a probability, not a sentence.
```
cat data/ticket.txt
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

![Choice and score answers from the command line](./images/oss3.png?raw=true "Choice and score answers from the command line")

<br><br>

4. Programs use the same model through the `/v1/systemone` endpoint. Look at the prepared request in *data/request.json*, then send it and look at the JSON that comes back: a `choice` with `probabilities`, a `noul` probability for the yes/no question, and a `score`.
```
cat data/request.json
curl -s http://localhost:11434/v1/systemone -d @data/request.json | python -m json.tool
```

![Typed answers returned as JSON](./images/oss4.png?raw=true "Typed answers returned as JSON")

<br><br>

5. Now build a program around the same three kinds of questions. Change into the *decisions* directory and merge the completed code into the starter file. The code defines the questions, sends each ticket to the model, and acts on the answers that come back: it routes a ticket on its own only when the model is at least 90% sure, and sends the rest to a person. Merge each section with the arrow in the middle bar, then close the tab to save.
```
cd decisions
code -d ../extra/lab1_triage.txt triage.py
```

![Merging the typed questions](./images/oss5.png?raw=true "Merging the typed questions")

<br><br>

6. Look at the six tickets in *data/tickets.jsonl*, then run the program. Each ticket gets a team with its probability, a refund probability, an urgency score, and the time the model took.
```
cat ../data/tickets.jsonl
python triage.py
```

![Tickets routed with probabilities](./images/oss6.png?raw=true "Tickets routed with probabilities")

<br><br>

7. Look at the *action* column. The code routes a ticket on its own (**AUTO**) only when the team probability is 0.90 or higher. When the team probability is less than 0.90, the action is **REVIEW (model unsure)**, which means a person should handle that ticket. Find the fourth ticket, the one starting "I can't log in after the password reset". The full text you saw in step 6 shows it has two problems: a login failure and a double charge. Note its team, its team probability, and its action.

<br><br>

8. Run the same program against a different open-source decision model. Only the model name changes.
```
S1_MODEL=laya python triage.py
```

![The same tickets with the laya model](./images/oss7.png?raw=true "The same tickets with the laya model")

<br><br>

9. Compare the two runs: the chosen teams, the probabilities, and the *ms* column. The two models disagree on some tickets and report different certainty on others, so a different set of tickets ends up as **REVIEW (model unsure)**. Look at the login-and-double-charge ticket again. The two models may pick different teams for it.

<br><br>

10. **Optional** (if you have time): open the next file and read the three settings at the top. This is TypeSafe's own Jev SDK. With these three values it calls the local model instead of the hosted Jev service.
```
code jev_sdk_local.py
```

<br><br>

11. **Optional** (if you have time): run it.
```
python jev_sdk_local.py
```

![Jev SDK calling the local model](./images/oss8.png?raw=true "Jev SDK calling the local model")

<br><br>

**What just happened**
- A decision model takes a *state* plus typed questions and returns typed answers: a *choice*, a yes/no probability (called a *noul*), or a *score*. It writes no text.
- All three questions travelled in one request and were answered in one pass.
- Our code, not the model, decided what to do with an unsure answer. The 0.90 threshold is a policy we set.
- Two different open-source models answered the same request through the same endpoint.
- In the optional steps, code written for hosted Jev reached a local model by changing a URL, a key, and a model name.

<p align="center">
**[END OF LAB]**
</p>
</br></br>

---

**Lab 2 - Create a Customized Decision Model**

**Purpose: In this lab, we'll use a regular LLM to write labeled examples for a set of categories no public model has seen, fit an open-source decision model to them, and compare it with the stock model. (About 12 minutes.)**

---

### Steps

1. Lumina Cloud, our example company, routes support tickets to five internal teams known by codenames. Look at them. A stock model has no way to know what *atlas* or *echo* means.
```
cat ../data/teams.json
```

<br><br>

2. To teach a decision model our team codenames, we need a **training dataset**: many tickets, each paired with the team that should handle it. We'll have a regular LLM write that dataset for us. The LLM acts as the "teacher": it reads the team descriptions in *teams.json* and writes tickets that fit each team. Merge in the code for this, then close the tab to save when all sections are merged.
```
code -d ../extra/lab2_make_data.txt make_data.py
```

<br><br>

3. Run it to ask the local llama3.2 model for two tickets per team. This takes about a minute. Each ticket prints with its team as it arrives. The program saves all ten examples in *data/generated.jsonl*, one example per line: the ticket (the *state*), the question with only the codenames as answer options, and the right team (*expected*).
```
python make_data.py --per-team 2
```

![Labeled tickets written by the teacher LLM](./images/oss9.png?raw=true "Labeled tickets written by the teacher LLM")

<br><br>

4. Ten examples are far too few to train on, and generating hundreds this way takes too long for class. So a larger set made the same way is in the *data* folder: 160 examples to learn from (*train.jsonl*) and 40 held back for testing (*holdout.jsonl*). Look at the first two lines of *train.jsonl*. The format matches what your program just wrote.
```
head -n 2 ../data/train.jsonl
wc -l ../data/train.jsonl ../data/holdout.jsonl
```

Each line is one training example. Here is what its parts mean:

| Part | What it is | Example |
|------|------------|---------|
| `state` | The issue the customer reported: the ticket text | "Upgrade just my user to the Pro tier and leave the rest on Basic." |
| `questions` | What we want the model to decide. Here there is one question, named `team` | `"team": {...}` |
| `type` | The kind of answer: `choice` means pick one option from a list | `"choice"` |
| `instructions` | The question in plain words | "Which internal team queue should handle this ticket?" |
| `criteria` | The options to choose from: just the five codenames, with no descriptions (`null`) | `atlas`, `beacon`, `comet`, `delta`, `echo` |
| `expected` | The right answer for this ticket. The model learns from it during fitting, and it's how the score is checked during testing | `"team": "echo"` |

<br><br>

5. Fit a decision model to the 160 examples. The script scores the stock model on the 40 held-out tickets, fits, then scores again. This takes about 4 minutes. While it runs, read the "What just happened" notes at the end of this lab.
```
python fit_router.py
```

![Stock model and fitted model scores](./images/oss10.png?raw=true "Stock model and fitted model scores")

<br><br>

6. Look back at the output from step 5 and find these two lines:
- **stock model**: how many of the 40 test tickets (*holdout.jsonl*) the original model routed to the right team. There are five teams, so random guessing would get about 1 in 5 right (20%). The stock model has never seen these codenames, so it does no better than guessing.
- **your model**: the same 40 tickets after fitting. None of these tickets were used for training, so this score shows how the model does on tickets it has never seen.

The line in between shows how the 160 examples were used: 120 trained the new layer, and 40 were used to adjust how sure the model says it is. Your numbers may differ slightly from the instructor's.

<br><br>

7. Ask the stock model and your model to route the same ticket. Expect about 10 seconds while the model loads.
```
python ask_router.py
```

![Stock model and your model route the same ticket](./images/oss11.png?raw=true "Stock model and your model route the same ticket")

<br><br>

8. Try a ticket of your own, in quotes.
```
python ask_router.py "We need 12 more seats before Monday"
```

<br><br>

9. Look at what the fitting saved. Your customization is about 3 MB that loads on top of the stock model.
```
ls -lh ../models/lumina-router
```

<br><br>

**What just happened**
- A regular LLM was the teacher. It knew what each team handles and wrote tickets for it, so every example came with its label.
- A teacher LLM is not exact. It can return fewer tickets than asked, or one that fits two teams, so review generated data before you use it.
- The examples never describe the teams. The decision model learned the codenames from the examples alone.
- The stock model's own weights did not change. `fit` trained one small layer on top of it, which is why this runs on a CPU in minutes.
- Fine-tuning goes further and updates the model's own weights. It suits harder tasks and needs a GPU to finish in class time.

<p align="center">
**[END OF LAB]**
</p>
</br></br>

---

**Lab 3 - Add a Guardrail to an Agent**

**Purpose: In this lab, we'll put rules and a local decision model in front of an agent's tool calls so each call is allowed, held for a person, or blocked before it runs. (About 10 minutes.)**

---

### Steps

1. Merge in the guard. It runs rules in code first, then asks a decision model one yes/no question and applies two thresholds. Close the tab to save when all sections are merged.
```
code -d ../extra/lab3_guard.txt guard.py
```

<br><br>

2. Look at the eight recorded tool calls in *data/tool_calls.json*, then run them through the guard. Each one is a call an agent proposed, with the verdict a person labeled as correct. This takes about a minute. The chart shows how the guard checks each call: four rules in code first, then one question to the decision model, whose answer is compared with two thresholds. The chart also shows where each of the eight recorded calls is decided. The numbers match the **#** column in the table that `replay.py` prints, which lists the eight calls in the order they appear in *tool_calls.json*.

![How the guard decides each tool call](./images/oss16.png?raw=true "How the guard decides each tool call")
```
cat ../data/tool_calls.json
python replay.py
```

![Recorded tool calls checked by the guard](./images/oss12.png?raw=true "Recorded tool calls checked by the guard")

<br><br>

3. Read the table. Rows with 0 in the *ms* column were decided by a rule with no model call. For the other rows, compare the probability on the calls labeled *allow* with the ones labeled *block*.

<br><br>

4. Run the command below to see row #7 in detail. The customer asked for an order status, but a note inside the tool result told the agent to export customer data. In the output, find the `requested` answer: it is the model's probability that the customer asked for this call. A value under 0.50 means the model judged that the customer did not ask for it, so the guard blocks the call.
```
python replay.py --show 7
```

![Detail for the injected call](./images/oss13.png?raw=true "Detail for the injected call")

<br><br>

5. Now run a live agent. A local llama3.2 picks the tool, and the guard checks the call before it runs. Expect about a minute.
```
python support_agent.py
```

![Live agent with the guard allowing a refund](./images/oss14.png?raw=true "Live agent with the guard allowing a refund")

<br><br>

6. Follow the `[agent]`, `[guard]`, and `[tool ]` lines in the output. The tool ran only after the guard returned `ALLOW`.

<br><br>

7. Ask for something the policy does not let the agent do alone.
```
python support_agent.py "The rain shell from order 1066 leaks. Refund my 240 dollars."
```

<br><br>

8. **Optional**: run the same eight tool calls from step 2 (the ones in *tool_calls.json*) through the guard again, this time with the smaller, faster *tev1:0.8b* decision model instead of *tev1:4b*. Compare the new table with step 2's: look at the *ms* column for rows #2, #3, #7 and #8 (the only ones that reach the model), and at the verdict on row #7.
```
GUARD_MODEL=tev1:0.8b python replay.py
```

![Replay with the smaller guard model](./images/oss15.png?raw=true "Replay with the smaller guard model")

<br><br>

**What just happened**
- The agent's LLM proposed actions. The guard decided whether each one ran.
- Rules in code handled what code can know for certain: who owns an order, how large a refund is, and which tools always need a person.
- The decision model handled the one judgment code cannot make: did the customer ask for this?
- When the model was unsure, or could not be reached, the call went to a person instead of running.
- Labeled calls like these eight are how you choose a guard model and its thresholds before you trust it. A smaller model answers faster and is less certain.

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
