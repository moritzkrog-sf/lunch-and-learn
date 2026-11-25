# Multiverse Trivia

## Goal

A small web game for a lunch-and-learn. Three colleagues play a trivia game about Multiverse, and the player with the most points wins. The presenter runs the game on a shared screen in an online meeting. The tone is relaxed and playful.

## How a game works

- The presenter starts a new game and enters the names of three players.
- Each player answers five questions, one after another.
- Every question is multiple choice with four options and one correct answer.
- Questions are worth different points. The harder a fact was to find, the more it is worth.
- After all questions are answered, the game shows the final scores and the winner.

## Questions

- The question bank has 50 questions in `data/questions.json`.
- Each question has a text, four answer options, one correct answer, points, a source and a few notes.
- The questions cover Multiverse and StackFuel: history, products, funding, customers and numbers.

## Screens

- **Start:** enter the player names and begin.
- **Question:** whose turn it is, the question, the options and the current scores.
- **Result:** final scores and the winner.

## Constraints

- Runs locally with Docker. The backend and the frontend are separate containers. SQLite is the database.
- Use these images, which are already in the local Docker cache: `python:3.12-slim` for the backend and `nginx:alpine` for the frontend. Do not pull other images.
- One command starts everything.
- No logins.
- It must be readable on a shared screen: large text, high contrast.
