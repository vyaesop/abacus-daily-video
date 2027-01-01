# Daily Abacus video

`python daily.py` takes the next **approved** script from `bank/`, records the voices, checks them, builds and renders the video,
checks the finished file, uploads it and schedules it on TikTok `abacus.et` through Buffer, at a random time (08:00-21:30 Addis) on the
next day that has nothing scheduled. Needs Python with `numpy pillow websocket-client`, `ffmpeg` and Chrome.

- `--list` shows the bank. `--make ID` only makes `out/ID.mp4`. `--stills ID 1,5,9` makes a contact sheet. `python test_daily.py` runs the offline tests.
- Secrets: `GEMINI_API_KEY`, `BUFFER_API_KEY`, `CLOUDINARY_URL` as environment variables, or a git-ignored `local.py`.
- The scripts, photos, screens and music are in `kit.enc` (encrypted; key in the `KIT_KEY` secret). `python pack.py FOLDER` on the owner's laptop rebuilds it after a change.
- GitHub runs it every morning (`.github/workflows/daily.yml`) and writes what it scheduled to `state.json`.

## What stops a bad video
1. The script: unknown characters or screens, digits in spoken text, a birr amount without `sources`, banned wording.
2. Every voice line is transcribed without showing the model the script, then compared. Missing words or too-fast lines are recorded again
   (up to four takes). If a line never passes, that video is dropped and the next script is tried.
3. The finished file: size, length, black frames, loudness, and the whole soundtrack transcribed once more.
No model here can judge an accent. That still needs a person.

## Writing a script (`bank/NN-name.json`)
`status` is `draft` until the owner approves it. `window: ["2027-01-16", "2027-01-18"]` keeps a holiday video to its days.
Each line has `who`, `text` (on screen), optional `say` (numbers in words) and `shot`:
`cast` (`cast`, `mood`, `hold`, `phone`, `crowd`), `phone` (`screen`, `focus`, `rings`), `proverb` (`lines`, `*red*`), `ledger` (`rows`, `photo`),
`card` (`icon`: clock, lock, steps), `tg` (a channel post: `photo`, `title`, `foot`, `btn`, optional `to` and `tap`), `chat` (the bot's chat: `msgs`). The Abacus sign-off is added automatically.
Rules learned from the owner: no label or ribbons, unrushed, real proverbs, ዳቦ by its price, only researched prices, never belittle anyone.
