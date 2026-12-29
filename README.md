# replymeme

A Claude Code skill that reads a Slack, X (Twitter) or Discord thread and then generates a meme. It writes no text reply.

![A Slack thread answered with one meme](launch/demo-slack.png)

## Install

Ask your AI:

> Install the replymeme skill from https://github.com/Exorust/replymeme

Or do it by hand (this is also what an AI agent must do):

```bash
git clone https://github.com/Exorust/replymeme ~/.replymeme
mkdir -p ~/.claude/skills
ln -s ~/.replymeme/skill ~/.claude/skills/replymeme
```

Then, in Claude Code: `/replymeme <link or pasted thread>`.

For options, add a count of 3 or 5: `/replymeme 3 <thread>` gives three wildly different memes and asks which one you want. The first time you run it, it asks how many memes you want each time and remembers the answer in `~/.config/replymeme/count`. Say "always give me 5" to change it.

## What is in this repository

- `skill/SKILL.md`: the instructions Claude follows (read the thread, pick a template, write the caption, render, hand over the image).
- `skill/scripts/meme.py`: renders the image through the free [memegen.link](https://memegen.link) API. It uses the Python 3 standard library only. Run `python3 skill/scripts/meme.py --test` to check it.
- `site/` contains a six-round game. Open `site/index.html` and pick one of three meme replies to each fictional Slack, X or Discord message. The replies were rendered with ReplyMeme and bundled locally. The game never posts anything.

## Guardrails

- It makes no meme for threads about a layoff, an illness, a safety incident or an angry customer.
- It posts for you only after you approve that exact image. By default the image goes to your clipboard.
- Caption text is sent to memegen.link to render the image. Do not put secrets in a caption. Set `MEMEGEN_API` to use your own copy of that service.

MIT licence. Built during the holidays on a whimsy.
