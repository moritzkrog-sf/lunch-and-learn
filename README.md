# Multiverse Trivia: follow along

A lunch-and-learn exercise. You give Claude Code a loose spec and watch it plan and build a small trivia game about Multiverse.

## What you need

Do `SETUP.md` first. In short:

- Claude Code. The easiest start is the Code tab in the Claude desktop app.
- Docker, running. The game runs in two containers.
- An internet connection. Docker pulls two small images (`python:3.12-slim` and `nginx:alpine`, about 200 MB together), and the backend installs a few packages.

## What is in this folder

- `spec.md`: what to build, in a few lines.
- `data/questions.json`: the 50 questions the game uses.
- `data/QUESTIONS-REVIEW.md`: the same questions with sources, for fact-checking.

The two data files contain the answers. If you want to play the game fairly, do not open them.

## Steps

1. Unzip the folder and open it in Claude Code.
2. Start in plan mode. Press Shift+Tab until it says plan mode, or start your prompt with `/plan`.
3. Give this prompt:

   ```
   /plan Read spec.md. Then make a plan for building this game. Ask me about anything that is unclear before you write code.
   ```

4. Answer Claude's questions. Short answers are fine.
5. Read the plan and approve it. Claude then builds the game.
6. When Claude is done, it tells you the address to open in your browser. Play a round.

## Good to know

- Claude asks before it edits files or runs commands. You decide how much freedom it gets.
- The facts come from public sources and can be wrong or out of date. A wrong question is part of the fun.
- Everything runs on your machine. The game stores its data in a local SQLite file.
