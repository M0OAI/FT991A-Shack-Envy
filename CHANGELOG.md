# Changelog





## 0.9.7 (21 December 2026)

- Noise reduction (Audio tab, NR): a DNR-style noise reduction for the sound played and recorded in the app, which also works in FM, where the radio has no DNR. Off, auto in FM, or always on, with a level from 1 (gentle) to 15 (strong) and a readout of how much is being turned down. It learns the steady hiss from the gaps in speech. It is in a separate file, nr-worklet.js, and needs the app to be started with the launcher.
- 🔊 Test sound (Audio tab, next to Audio check): plays three beeps through the device chosen in To, to tell a speaker problem from a radio-audio problem. It restarts the app's sound if the browser had paused it.
- Audio check now also lists the audio outputs, the one chosen in To, and whether the app's sound output is running, muted or paused.

## 0.9.6 (21 December 2026)

- One set of scan controls everywhere: ▶ Start · ❚❚ Hold (▶ Resume) · ⏭ Skip · ■ Stop, in the same order and style on the Radio tab, the scan panel on the Radio memories and Library tabs, frequency search, the Broadcast tab and the Band ranges panel.
- Hold, Skip and Stop act on whatever is scanning (the app's scan or search, the radio's own scan, or the broadcast scan), whichever tab you press them on. Esc still stops any scan.
- Hold now stops on the current channel straight away, even while the scan is moving through quiet channels (before, it only worked once the scan had stopped on activity).
- The radio's own scan (▶ Scan on radio in Band ranges, or a scan started on the radio) can be held, resumed, skipped and stopped from the app.
- Broadcast band scan gains Hold and Skip (Skip moves on to the next band).
- Phone remote: adds ❚❚ Hold / ▶ Resume beside Skip and Stop, and shows the radio's own scan and the broadcast scan.

## 0.9.5 (21 December 2026)

- Auto boost (Audio tab, EQ row): lifts quiet stations, such as a repeater with low audio, towards the level of the others, up to +18 dB. It only boosts, holds between overs so the noise isn't lifted, and sits before the limiter so it can't clip.
- Band ranges are started once from the transmit ranges on the App tab (IARU region or WG5EEK). After that your own edits are kept as your default band ranges, and "Use my default band ranges" puts them into any channel set.
- Changing to a transmit range with fewer pairs now changes only the pairs that differ and leaves the rest as they were, because the radio can't erase memories over CAT.
- Upper band edges are kept 5 kHz inside the radio's coverage (55.995, 163.995 and 469.995 MHz): the radio refused memories exactly on 56, 164 and 470 MHz.
- The 30–56 MHz part of a wide range is named 6 m.

## 0.9.4 (21 December 2026)

- Band ranges (PMS): the radio's nine band-edge pairs P-1 to P-9 as one table on the Radio memories tab, with UK segment presets, your transmit ranges, a same-band check, writing to the radio and a "Scan on radio" button.
- A→B and A⇄B now show the result in the app straight away and say if the radio didn't do it; A→B also works in memory mode.
- Saved recordings now report their real length (Chrome leaves it out of WebM files, so players guessed wrongly).

## 0.9.3 (21 December 2026)

- V/M now drives the display: in memory mode the channel name is shown large (with its CH number and frequency), in VFO mode the frequency. The name is read from the radio if the channel isn't in the app's set.
- ◀ ▶ step through the programmed memory channels in memory mode (skipping empty ones), and tune by the step in VFO mode, instead of pulling the radio out of memory mode.
- V/M says why if the radio can't switch (empty memory channel, or a scan running).

## 0.9.2 (21 December 2026)

- Windows Defender flagged index.html as "Trojan:Script/Wacatac.B!ml" (a machine-learning guess, not real malware). Removed the two code patterns such guesses look for: the noise blanker's audio code is no longer turned into a base64 script address inside the page (it is now its own file, nb-worklet.js), and files are saved only through the browser's Save dialog instead of hidden download links.

## 0.9.1 (20 December 2026)

- Windows launcher no longer falls back to a PowerShell web server (serve.ps1 removed): that pattern set off false virus warnings in Windows Defender. Python 3 is now needed on Windows, and the launcher says how to get it if it's missing.
- Project web page with a playable demo video; GoatCounter visit counting on that page only (the app sends nothing).

## 0.9 beta (December 2026)

First public release, as **Shack Envy — FT-991A Control Suite** (developed in beta as "991A Deck").

- Radio control, function group and custom tiles, memory scan with scan heat map and activity history, two watch lists
- Radio memories: read, edit and write (tones verified on a real radio), channel sets, RT Systems and CHIRP import, order by channel, frequency, mode or activity
- Channel library with memory planner
- Radio power on/off from the app (CAT PS0, and Yaesu's PS1 wake-up), including switching on at connect
- CW decoder (CW-U and CW-L, 5–50 WPM, follows speed and pitch)
- Radio settings (all 153 menu items) and menu profiles
- Computer audio with filters, EQ, passband display and recording
- Transmit from the computer's microphone
- Transmit ranges: IARU Region 1/2/3, WG5EEK modified firmware, Custom
- Phone remote over home Wi-Fi (PIN, local certificate, listen, control, transmit off by default)
- Baud-rate auto-detect; the CAT port is remembered
- AGC button steps FAST → MID → SLOW → AUTO (OFF left out to protect the audio stages)
- Per-channel repeater offsets, set on the radio automatically when a channel is selected (checked on local repeaters by M9VGN)
- Channel library as the master list: library edits pass to the radio memories; direct memory edits offer "Update library" or "Use temporarily"
- Unwritten changes clearly marked (tab badge, banner, row tags)
- Voice hits and silent hits counted separately in the activity monitor
- Faster scanning (dwell spent re-checking the squelch); antenna tuner tile; prominent radio power switch
- Audio check measures the radio audio actually playing
- Export all now includes the Channel library and activity history
- User guide (PDF) in docs/, with a "Start here: radio and audio set-up" section
