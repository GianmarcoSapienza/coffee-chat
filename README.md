# Before Coffee

Can a small AI model on a normal laptop read your business emails and tell you what
matters, without sending them to an AI provider? This is an experiment that answers:
**partly, and not well enough to trust it.**

![The page with invented emails: sender, subject and one sentence for each](docs/screenshot.png)

*Invented emails, translated and summarised on the laptop. The first summary is wrong:
the email says that we risk the 8,000 euro penalty, not the client. It is easy to miss.*

> **Status: closed experiment.** The demo works with invented emails. The connection to
> a real mailbox was planned and never built.

## The idea

Big providers offer AI summaries, but they work on their servers. Some people, like
lawyers, doctors and accountants, prefer that their emails are not processed by another
AI service. Here the AI part runs on the computer. The emails themselves would still
live at the mail provider.

## What happened

1. **Invented emails: 20 out of 20.** The first version sorted emails into four groups
   by importance. It looked finished.
2. **Real emails: about half.** On public business emails (Enron, W3C mailing lists,
   Podesta and DNC) the same version got about 50% right.
3. **Better instructions did not help much.** Neither did extra fields or examples.
4. **Sorting was removed.** The tool now writes one sentence per email and the reader
   decides what matters.
5. **A model twice as large was not clearly better,** only slower.

## Numbers

Apple M2 Pro, 16 GB, December 2026.

**Sorting into 4 groups**, correct answers of `qwen3.5:4b` against a plain list of
keywords such as "urgent" and "deadline":

| Emails | Local AI | Keywords |
|---|---|---|
| Podesta and DNC, 40 emails (the cleanest test) | **29** | 21 |
| Enron and W3C, 81 emails (see the warning) | 39 | 43 |
| Important emails missed, out of 10 | 6 | 3 |

**One-sentence summaries**, the same 42 real emails:

| | `qwen3.5:4b` | `qwen3.5:9b` |
|---|---|---|
| Summaries with a wrong meaning | about 5 | about 6 |
| Seconds per email | 1.8 | 3.1 |
| Memory in use | 10 GB | 13 GB |

### Read these numbers with care

- **The Enron and W3C test was not blind.** The instructions and the keyword list were
  updated after reading those emails, and words like "overdue" were added to the list
  after seeing the urgent ones. This probably helps the keywords, so "6 against 3" is
  not a fair comparison. Podesta and DNC were read only after both were final.
- **One judge.** The right answers were decided by Claude, the AI that also wrote the
  code, and no person checked them. Two people would also disagree on some.
- **Few important emails.** Only 10, and 5 of them were chosen by hand.
- **Two models, one family, one laptop, mostly English emails.** No cloud model was
  tested, so nothing here shows that a paid one would do better, or by how much.

## Three mistakes worth knowing

1. **Who asks and who confirms.** Someone asked for confirmation that a card had
   arrived. The summary said that they were confirming it.
2. **The calm urgent email.** A short notice said that an operation was not allowed the
   next day. No alarming word, so the model filed it as "good to know".
3. **The copied example.** The instructions had an example about moving a meeting. The
   model gave that sentence as the summary of two unrelated real emails. It looked
   perfectly normal, and only reading the originals showed it.

## What I take from it

- Test data written for the test makes everything look good. Real data came late here
  and changed the project.
- A summary that is wrong but well written is worse than no summary.
- Compare with something simple. Without the keyword list, 50% would have had no meaning.
- Privacy has a price: on this laptop, it was paid in quality.

## Try it

You need Python 3.12 and [Ollama](https://ollama.com).

```bash
git clone https://github.com/GianmarcoSapienza/coffee-chat.git
cd coffee-chat
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
python main.py --source fake
```

The page opens in the browser after about a minute. Tests, which do not need Ollama:
`python -m pytest`.

## How it works

```
emails (JSON) -> plain text -> local LLM, one sentence each -> HTML page
```

If the model fails, the email still appears, marked as not summarised. An email can also
contain orders for the AI: the prompt says to ignore them, but one invented email shows
that they can still leak into the summary.

The real emails are not in this repository, because they contain names and words of real
people. The Podesta and DNC emails were stolen before being published. The sorting
version, with its evaluation code and labels, is in the history at commit
[`45c592b`](https://github.com/GianmarcoSapienza/coffee-chat/tree/45c592b).
The original plan is in [PROJECT.md](PROJECT.md).

Built with [Claude Code](https://claude.com/claude-code).
