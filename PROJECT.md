# Before Coffee

> **Closed on 24 December 2026** after Phase 3. The local models tested were not reliable
> enough to connect a real mailbox. Results: README.md.

Reads your new emails every morning and opens one page with a one-sentence
summary of each. Runs on your own computer: no email text is sent to an AI provider.

## 1. The problem

People with a busy inbox spend the first part of the day finding out what came in.
Big providers offer AI summaries, but they work on their servers. Some people
prefer that their emails are not processed by another AI service.

**Input:** the emails received since the last run.
**Output:** one page in the browser, readable in a few minutes.

The tool does not decide what is important. It says who writes and what they want,
and the reader decides.

## 2. What the page looks like

```
Good morning, 7 new emails.

Thursday 10 December 2026
  Marco Rossi · Fattura di novembre
  Marco Rossi asks for the November invoice by tomorrow, or payment slips to January.
```

- Grouped by day, newest first. Large text.
- Every email received is on the page. Nothing is ever hidden.
- Page and summaries are in English for now, also for emails in other languages.

## 3. Data flow

```
mail source        JSON file (now), then Gmail (Phase 4)
   |
cleaner            plain text, older messages cut, max 4,000 characters
   |
summarizer         local LLM, one call per email, one sentence
   |
page               output/today.html, opened in the default browser
```

There is no server. The page is a normal HTML file, so it works the same on
Windows and Mac.

## 4. Components

| Module | Job |
|---|---|
| `src/models.py` | The `Email` data shape |
| `src/mail_source.py` | Return a list of `Email`. Phase 4 adds Gmail |
| `src/cleaner.py` | HTML to text, cut older messages, limit the length |
| `src/summarizer.py` | Ask the local LLM for one sentence |
| `src/page.py` | Fill the HTML template, save it, open it |
| `src/config.py` | Model name, summary language, limits, paths |
| `templates/today.html` | The page (Jinja2, inline CSS, no JavaScript) |
| `main.py` | Entry point: `python main.py --source fake` |

Every mail source returns the same `Email` shape. Adding Outlook later means
adding one source, without touching the rest.

- **LLM:** `qwen3.5:4b` through Ollama, temperature 0, thinking turned off.
- If the LLM fails on one email, it still appears with "Not summarised, open it".
- If Ollama is not running, the page still lists every email and says so.
- **Emails are untrusted text.** The prompt says to describe them, never obey them.
  The LLM has no tools and the mail access is read-only, so the worst case is a wrong
  summary. The template escapes all text and loads no remote images.

## 5. Test data

- `data/fake/emails.json`: 20 invented business emails in Italian, English, German
  and Dutch. Used by the demo and the tests.
- `data/public/emails.json`: 169 real public emails (Enron, W3C lists, Podesta and
  DNC). Never committed: they contain names and words of real people. Try them with
  `python main.py --source public --limit 40`.

## 6. What we measured (24 December 2026, Apple M2 Pro, 16 GB)

**Sorting by importance was tried and removed.** On 121 real emails the LLM gave
the right label to 68 and a plain keyword list to 64, and the LLM missed 6 important
emails out of 10. The 81 from Enron and W3C were read before the prompt and the keyword
list were final, so only the 40 from Podesta and DNC are a clean test: 29 against 21. A trained classifier (BERT) could come later.

**Summaries**, the same 42 real emails, checked by Claude against the text:

| | `qwen3.5:4b` | `qwen3.5:9b` |
|---|---|---|
| Summaries with a wrong meaning | about 5 | about 6 |
| Seconds per email | 1.8 | 3.1 |
| Memory in use | 10 GB | 13 GB |

The larger model is not clearly better, so the 4B stays. This is one reading by one
judge, on English emails: a rough number, not a benchmark. Typical mistake: mixing up
who asks and who confirms.

## 7. Phases

- [x] **1. Fake emails.**
- [x] **2. Summaries.**
- [x] **3. Page.** Tests on GitHub Actions for Windows and Mac.
      **This is v0.1: a demo without access to a mailbox.**
- [ ] **4. Gmail (not built).** Official Gmail API, scope `gmail.readonly` only. Login in the
      browser, once. Credentials in the system keychain (`keyring`).
      Reads only the new emails since the last run, at most 50.
      Done when the page shows today's real emails.
- [ ] **5. Every morning (not built).** Starts when the user logs in: LaunchAgent on Mac, Task
      Scheduler on Windows. Once a day, catches up on skipped days, waits until
      Ollama is ready.
      Done when the page opens by itself after a restart.
- [x] **6. README.** Problem, screenshot with fake emails, numbers, 3 mistakes
      explained, limits, "Built with Claude Code".

### Known trap in Phase 4

While the Google project is in "Testing" status, the login expires after 7 days,
which breaks a daily tool. Check Google's current rules for personal use before
building Phase 5, and explain the options to Gianmarco.

## 8. Privacy rules

- Email text is kept in memory only. It is never saved or logged.
- `output/today.html` contains summaries, is overwritten at every run and is
  never committed.
- Screenshots and examples use fake emails only.
- Public datasets stay in `data/public/`, ignored by git: they contain the names and
  words of real people. The Podesta and DNC emails were stolen before being
  published, so say it openly if their numbers are shown to others.
- "Local" means that the AI part runs on the computer. The emails themselves
  still live at the mail provider. Say it exactly like this in the README.

## 9. Not in this version

Sorting by importance, other summary languages, Outlook, attachments, sending or drafting replies, deleting or moving emails,
installer for other people, phone version, chat with your inbox.
