# Testing

## Offline checks (no permissions needed)

Unit tests for the voice engine. The network is blocked inside the tests, so nothing is
sent anywhere:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

Preview how a reply will be cleaned up for speech, without playing it:

```bash
bin/jarvis-voice say --dry-run "**Done.** Report saved to ~/Documents/reports/today.txt"
```

Build the app and print what it currently sees. `--status` is read-only:

```bash
jarvis/build.sh
```

```bash
jarvis/build/Jarvis.app/Contents/MacOS/Jarvis --status
```

## Live checks (Skydive running)

1. **Voice.** `bin/jarvis-voice say "Good evening, sir."` should play in George's voice
   within about a second (the first run loads the model).
2. **Speak bar.** Press ⌃⌥J, type a line, press Return. The bar closes, focus returns to
   the app you were in, and the "Jarvis speaking…" badge shows until speech ends.
   Submit two lines quickly: the second waits for the first.
3. **Greeting.** Start Skydive. You should hear the greeting before its microphone opens.
4. **Reminder.** Run Jarvis with a short timer, start Skydive, and leave it listening:

   ```bash
   jarvis/build/Jarvis.app/Contents/MacOS/Jarvis --remind-after 60 --no-auto-stop
   ```

   The reminder appears after a minute of Skydive doing nothing, and closes when Skydive
   starts working.
5. **Stop.** With Accessibility granted, start Skydive listening and run the stop trials.
   Each trial waits for Skydive to be listening, counts down 8 s so you can set up the
   starting state (another app in front, Skydive in front, full screen…), stops it, and
   records the result to `recordings/esc-trials.tsv`:

   ```bash
   jarvis/trials/esc-trials.sh 5 "other app in front, idle"
   ```

   Don't type into Skydive's text box during a trial; that is the one known way an Esc
   gets swallowed. Auto-stop only acts when you've been away from the keyboard and
   mouse, so this doesn't happen in normal use.

## Known gaps

- Skydive's panel layout and the word "Listening" are observed, not documented, and
  English-only. After a Skydive update, re-run check 4.
- Tested on one Mac so far; other display layouts and macOS versions are untested.
- The Codex `Stop` hook example (`hooks/hooks.example.json`) is unverified for Skydive.
