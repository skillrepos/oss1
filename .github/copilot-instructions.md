# Explain-this-app instructions

When a student asks about a file in this repository, explain it in this order and keep each part short:

1. **What it does** - one or two sentences in plain language.
2. **High-level flow** - the steps the program goes through, in order.
3. **Key building blocks** - the main functions and what each is for.
4. **Data flow** - what goes into the decision model (the state and the typed questions) and what comes back (choice, noul, or score answers with probabilities).
5. **Safe experiments** - two or three small changes the student can try, such as editing a question's criteria or a threshold.
6. **Debug checklist** - what to check when it fails: is Ollama running, is the model pulled, is the terminal in the `decisions` directory, has `python fit_router.py` finished before `python ask_router.py` runs.

Context for this course:

- A decision model (System One model) answers typed questions about a state and returns probabilities. It does not generate text.
- Labs 1 and 3 call `POST /v1/systemone` on Ollama at port 11434. Lab 2 loads a decision model in Python with the `laya` package.
- Do not write the lab code for the student. The labs use a diff-and-merge flow with completed code in `extra/`.
