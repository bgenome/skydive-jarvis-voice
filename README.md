# Jarvis Hebrew for Skydive

This branch replaces the Swift menu app's Kokoro backend with Nakdimon 2 and two installed Apple voices. [Upstream notes](UPSTREAM.md) refer to the original English build.

## Setup

On Apple Silicon with macOS 26 or newer, quit the old Jarvis and run **bash install.command** in a permanent checkout. Leave the checkout in place. The app references its engine there. The installer uses Apple Command Line Tools and uv, downloading Python 3.14 and hashed binary packages on first run. It installs uv if missing. If a voice is unavailable, download Hebrew (Israel) and English (US or UK) in System Settings → Accessibility → Read & Speak, then rerun. Move any previous Jarvis Hebrew.app out of ~/Applications before reinstalling.

The installer compiles, signs, launches and plays a test. Paste hebrew/skydive.txt into ChatGPT → Settings → Integrations → Skydive → Custom instructions and restart Skydive. Keep Jarvis running. Open at Login is optional. Idle monitoring and automatic stopping default to off. No extra Accessibility permission is needed for manual speech. Skydive needs its normal Mac control permissions.

## Check speech

Press Control-Option-J, enter **בדקתי את ה־API עם GitHub Actions והכול עובד** and press Return. Control-Option-Period interrupts the queue. Then ask Skydive to repeat that sentence and verify the Jarvis bar appears and closes. If manual playback works but Skydive misses the bar, check instructions and hotkey conflicts. Headphones prevent microphone feedback.

Speech is triggered by the agent following instructions, without access to a response event stream. The spoken wording may differ or be skipped. Each submission is capped at 2,000 characters. Playback starts a new say process per language run, so pauses are possible. Apple voices may ignore some points or read isolated Hebrew prefixes as letters. Use the pronunciation dictionary at hebrew/terms.json for English overrides. Explicitly pointed Hebrew words are preserved. If inference fails, speech continues without generated marks.

To inspect routing without playback, run **echo 'שלום API' | bin/jarvis-hebrew --preview**. Speech and Nikud run offline after setup. Skydive itself still uses its normal network service. This tool does not sanitize secrets. Do not submit them.

To remove, quit Jarvis Hebrew, remove its Skydive instructions, then move ~/Applications/Jarvis Hebrew.app and this checkout to Trash. Save local changes first. uv, its shared cache, Command Line Tools and Apple voices remain installed.
