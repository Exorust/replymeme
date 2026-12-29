---
name: replymeme
description: Replies to a Slack, X (Twitter) or Discord thread with a meme and nothing else. Reads the thread, picks a meme template that fits, writes the caption and renders a PNG. Use when the user says /replymeme, "reply with a meme", "meme this thread", "respond in memes", or pastes a thread or link and asks for a meme reply.
---

# replymeme

The reply is one meme image. No text goes with it.

## Quick start

```bash
python3 scripts/meme.py --list sync          # find a template by word
python3 scripts/meme.py yodawg "yo dawg i heard you like syncs" "so we booked a sync about the sync"
```

The second command saves a PNG, copies it to the macOS clipboard and prints the file path and the image URL.

## How many memes

The count is 1, 3 or 5. Use the first of these that applies:

1. A number in the request: `/replymeme 3 <thread>`, "give me 5", "three options". This applies to this run only.
2. The saved setting: run `cat ~/.config/replymeme/count 2>/dev/null`.
3. No saved setting (first run): ask the user once, "How many memes do you want each time: 1, 3 or 5?", then save the answer with `mkdir -p ~/.config/replymeme && echo <n> > ~/.config/replymeme/count`. Tell them in one line that they can change it later by saying "always give me <n>". If the session cannot ask or the user does not answer, use 1 and do not save.

When the user says "always give me <n>", "set the count to <n>" or similar, write the new number to the same file.

Round any other number to the nearest of 1, 3 and 5.

With 3 or 5, the memes must be wildly different from each other, not one joke with three captions:

- Each meme uses a different template, and no two come from the same row of the table.
- Each meme takes a different angle on the thread: for example one about the message itself, one about the person's situation, one about what will happen next, one absurd, one dry.
- Each meme carries a different reaction (doubt, tiredness, "told you so", celebration, fake calm).
- Do not reuse a punchline or the same key phrase in two memes.

## Workflow

1. **Get the thread.** Use the first source that works:
   - X link or tweet id: `twitter tweet <id>` (shows the tweet and its replies; do not use the compact flag, it cuts the text. Ignore tweets after the replies that are not addressed to the thread author).
   - Slack link: the Slack connector, if it is connected in this session.
   - Discord, or anything else: ask the user to paste the messages or a screenshot.
   - Pasted text or a screenshot always works. Do not ask for a link if the text is already there.
2. **Find the one thing to answer.** Read the whole thread, then name in one sentence the message and the feeling the reply has to carry (agreement, doubt, tiredness, "told you so", celebration). A meme answers one point. Do not try to answer three. When the count is 3 or 5, write one such sentence for each meme before you pick templates, and check that the sentences differ.
3. **Pick the template.** Start from the table below. If nothing fits, run `scripts/meme.py --list <word>`, or `--list` with no word for all templates. Choose by the reaction the reader should feel (doubt, tiredness, "told you so"), not by the topic of the thread: pick the row in the table by that reaction. `--list` searches template names and keywords only, so search for the name of a meme (`--list drake`), not for a feeling. The template must match the *shape* of the joke, not only the subject.
4. **Write the caption.**
   - Use the thread's own words: the project name, the number, the phrase someone repeated.
   - Each line has 8 words or fewer. The punchline is the last line.
   - Match the number of lines the template takes (`--list` shows it).
   - Do not explain the joke. Do not add hashtags or emoji.
5. **Render and look at it.** Run `scripts/meme.py <template> "line 1" "line 2"`, then open the PNG with the Read tool. If the text is cut off, too small, or lands on the wrong panel, shorten it and render again.
6. **Give the user the image.** Show the file path and say that the image is on the clipboard. Do not write a text reply for the thread. With 3 or 5 memes, repeat steps 3 to 5 for each one, then show them as a numbered list with one line each (template and angle), and ask which number to use. The clipboard holds only the last render, so when the user picks one, run its `scripts/meme.py` command again to put that image on the clipboard. If the user asks for more options after a count of 1, render up to two more under the same rules.
7. **Post only when the user says yes to that exact meme.** Never post more than one. For X: `twitter reply <tweet_id> "" -i <png>`. For Slack and Discord the user pastes from the clipboard, unless a connector that can upload files is connected.

## Templates by situation

| The thread says | Template id | Lines |
|---|---|---|
| Two options, one clearly better | `drake` | 2 |
| Someone is distracted by a new thing | `db` | 3 |
| A meeting about a meeting, a tool inside a tool | `yodawg` | 2 |
| Everything is broken and someone is calm | `fine` | 2 |
| A bold claim that will not survive contact | `wonka` | 2 |
| "Is this X or is it Y?" | `fry` | 2 |
| A plan with a missing step | `gru` | 4 |
| One small change caused a disaster | `disastergirl` | 2 |
| Shock at an obvious result | `pikachu` | 3 |
| An idea that gets worse (or better) each step | `vince` | 3 |
| Two people who are the same | `spiderman` | 2 |
| An unpopular opinion | `cmm` | 1 |
| A simple fix the team ignored | `rollsafe` | 2 |
| Numbers went up for no good reason | `stonks` | 2 |
| Beginner and expert agree, the middle argues | `midwit` | 3 |
| "One does not simply..." | `mordor` | 2 |
| The same thing happened again | `ive` | 2 |
| Praise, a win, a ship | `success` | 2 |
| Someone misreads what a thing is | `pigeon` | 3 |
| Two groups agree on one thing | `handshake` | 3 |

## When a meme is the wrong reply

Stop and tell the user "this one needs words" when the thread is about a death, an illness, a layoff, a safety incident, a complaint about a person, or a customer who is angry. Do not make a meme that mocks who someone is. Mock the situation.

## Checks

`python3 scripts/meme.py --test` checks the caption encoding and the credit bar. The script adds a thin bar under every image that says "generated with replymeme.lol"; do not put that text in a caption. Images come from the free public API at api.memegen.link, so the caption text is sent to that service. Do not put private names or secrets in a caption.
