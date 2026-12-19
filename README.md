# Fovea

![GitHub last commit](https://img.shields.io/github/last-commit/JatinChauhan008/Fovea)
![GitHub top language](https://img.shields.io/github/languages/top/JatinChauhan008/Fovea)
![GitHub repo size](https://img.shields.io/github/repo-size/JatinChauhan008/Fovea)

A speed reader for PDFs that shows one word at a time, so your eyes stay still and the words come to you.

![The Fovea reader showing one word with its focus letter in red](docs/reader.png)

## Table of Contents

- [The Reading Technique](#the-reading-technique)
- [Included Tools](#included-tools)
  - [Library](#1-library)
  - [Reader](#2-reader)
  - [Stats](#3-stats)
- [How to Use](#how-to-use)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Features](#features)
- [Settings](#settings)
- [Built With](#built-with)
- [Contributing](#contributing)

## The Reading Technique

Fovea uses **RSVP (Rapid Serial Visual Presentation)**: words appear one after another in the same place, instead of being laid out across a page.

- **Less eye movement** - In normal reading, your eyes jump from word to word and line to line. With RSVP, they stay in one spot.
- **A focus letter** - A word is easiest to recognise when you look slightly left of its centre, known as the **Optimal Recognition Point (ORP)**. Fovea marks that letter in red and keeps it in the same position for every word.
- **Natural rhythm** - Long words stay on screen 1.5 times longer, commas 1.3 times and sentence endings 2 times, giving you a moment to take them in.

The name comes from the **fovea**, the small part of the eye that gives you your sharpest vision.

> **Tip:** Start at around 250 words per minute and speed up gradually. Going faster usually means understanding less, and RSVP makes it harder to glance back, so slow down for difficult or important text.

## Included Tools

### 1. Library

- **PDF Upload** - Add a text-based PDF of up to 40 MB by choosing it or dropping it on the page.
- **Continue Reading** - Jump back to the page where you stopped.
- **Reading Time** - See how long each document will take at your speed.

### 2. Reader

- **One-Word Display** - Each word appears in the same spot, with the letter to focus on in red.
- **Speed Control** - Read at 100 to 900 words per minute.
- **Natural Pauses** - Long words and the ends of sentences stay on screen a little longer.
- **Page Jump** - Go straight to any page.

### 3. Stats

- **Reading Totals** - Words read, time spent and documents finished.
- **Speed Trend** - Your average speed for each day you read.
- **Reading Streak** - How many days in a row you have read.

## How to Use

You need [Python 3.11+](https://www.python.org), [uv](https://docs.astral.sh/uv/) and [Node.js 20.9+](https://nodejs.org).

1. Start the backend:

   ```bash
   cd backend
   uv run uvicorn app.main:app --port 8000
   ```

2. In a second terminal, start the frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. Open http://localhost:3000, add a PDF and press **Play**. There is no account to create.

> **Note:** Fovea has no login, so anyone who can open it can read and delete your documents. Run it on your own computer, not on a public server.

## Keyboard Shortcuts

- **Space** - Play or pause.
- **← / →** - Back or forward one word.
- **Shift + ← / →** - Back or forward one sentence.
- **↑ / ↓** - Speed up or slow down by 25 words per minute.
- **Esc** - Pause.

## Features

- Simple and distraction-free interface.
- No login or sign-up.
- Remembers your place in every document.
- Cleans up page numbers, repeated headers and words split across lines.
- Your PDFs stay on your own computer.
- Works on desktop and mobile screens, in light and dark mode.

Scanned PDFs need OCR first, because Fovea reads only the text layer.

## Settings

Everything works without any setup. To change something, copy `backend/.env.example` to `backend/.env` and edit it; each setting is explained there.

## Built With

- **Frontend** - Next.js, React, TypeScript and Tailwind CSS.
- **Backend** - FastAPI, SQLAlchemy, SQLite and PyMuPDF.

## Contributing

Support this project by giving it a star ⭐. Thanks!

Feel free to suggest improvements or report any issues in the [repository](https://github.com/JatinChauhan008/Fovea/issues).
