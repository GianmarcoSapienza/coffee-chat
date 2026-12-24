# Before Coffee

Local tool that reads new emails, writes a one-sentence summary of each with a local
LLM and opens one HTML page in the browser, by day. It does not sort by importance.
Full plan, data shapes, metrics and phases: PROJECT.md. Read the current phase
before starting it.

## Status
Current: closed as an experiment on 24 December 2026, results in README.md
Next:    nothing planned. Phases 4 and 5 were not built

Update these two lines and tick the box in PROJECT.md when a phase is done.

## How to work with me
- Reply in Italian, in simple words. Code, comments, docs and commits in English.
  Text shown on the page and summaries: English for now.
- Do Phases 1 to 3 in one go, without waiting for my ok in between. After each
  phase: run its "Done when" check, fix what fails, commit, and tell me in 3 lines
  what works now.
- Stop after Phase 3: open the page for me, show the evaluation table and list the
  emails the model got wrong. Start Phase 4 when I say so.
- Phase 4 needs me for the Google setup. Guide me one step at a time and wait.
- Keep SPIEGAZIONE.md up to date after each phase: in Italian, for me, not
  committed. For each module: what goes in, what comes out, why it is done this
  way, with one real example. After Phase 6 add 8 questions an interviewer could
  ask, with short answers.
- Stop and ask only if you need a paid service, a new model, or a change to the
  plan in PROJECT.md.
- Keep it small. Do not add anything listed under "Not in this version".

## Code rules
- One responsibility per file in src/. main.py only connects the pieces.
- Plain functions, no classes except the data shapes in models.py.
- Modules in src/ never print: they take inputs and return data.
- Type hints and short docstrings. Comments explain why, not what.
- Must run on Windows and Mac: pathlib for paths, encoding="utf-8" on every file,
  no shell commands inside the code.
- One test file per module. Tests never call Ollama, Gmail or the network.

## Rules that must never break
- Every email received appears on the page, even when the summary fails.
- No example sentences in the prompt: the model copies them into real summaries.
- Report the numbers you actually get.

## Privacy
- Gmail scope: gmail.readonly and nothing else.
- Never save, log or print the text of real emails. Never use them in tests,
  examples, commits or screenshots.
- Exception: the public datasets in data/public/ can be saved and read locally.
  Never commit or quote them.
- Do not open or read my real emails yourself. In Phase 4 I run the program and
  tell you what I see.
- Free and local only: Ollama. No external AI service.

## Git
- I set up the venv and the GitHub repo. Check that the venv is active before
  installing anything.
- Before the first commit, make sure .gitignore covers: my venv folder (whatever
  its name), output/, credentials*.json, token*, .env, SPIEGAZIONE.md, .DS_Store.
- One commit per finished step, with a one-line message about the change.
  Never quote my prompts in it.
