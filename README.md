<p align="center"><img src="docs/shack-envy-banner.png" alt="Shack Envy — FT-991A Control Suite. Shack to the Future: an established radio, a whole new operating experience." width="800"></p>

# Shack Envy — FT-991A Control Suite

*Shack to the Future: an established radio, a whole new operating experience.* A sister project to [Waterfall Envy](https://github.com/M0OAI/FT991A-Waterfall-Envy).

A free control panel, memory manager and menu manager for the **Yaesu FT-991A**, running in Chrome or Edge.

It connects to the radio over the normal USB cable using Yaesu's published CAT commands. You don't need RT Systems or a programming cable: just the radio's USB lead (Windows also needs the Silicon Labs CP210x driver the radio already uses).

<p align="center">
  <a href="https://github.com/M0OAI/FT991A-Shack-Envy/raw/main/download/Shack-Envy.zip"><b>⬇ Download Shack Envy</b></a> &nbsp;·&nbsp;
  <a href="docs/Shack-Envy-User-Guide.pdf"><b>📖 User guide (PDF)</b></a> &nbsp;·&nbsp;
  <a href="docs/Shack-Envy-Test-and-Safety-Report.pdf"><b>✅ Test and safety report (PDF)</b></a> &nbsp;·&nbsp;
  <a href="https://m0oai.github.io/FT991A-Shack-Envy/"><b>▶ 45-second demo</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/M0OAI/FT991A-Shack-Envy/issues"><b>Report a problem</b></a>
</p>

**New here?** Download the zip, unzip it somewhere permanent (such as Documents), double-click the launcher for your computer, then follow **"Start here: radio and audio set-up"** at the front of the [user guide](docs/Shack-Envy-User-Guide.pdf). Most first-day problems (no sound on the computer) are covered there: RF gain fully up, squelch open, and Chrome allowed to use the radio's audio.

> **Status: beta.** It is in daily use and tested on a real FT-991A, but expect rough edges. Please report problems on the Issues page.

> **Please share the link, not the file.** If you'd like to tell others about Shack Envy, share a link to this GitHub page, but please don't post the files or zip on social media, forums or file-sharing sites. Copies passed around go out of date, miss safety fixes, and could be altered by someone else. This page always has the latest, genuine version.

## Why use it

- **Free and open source.** No RT Systems licence, programming cable or extra driver: just the radio's USB lead and Chrome or Edge.
- **Scan heat map.** See at a glance which channels are really in use where you are: one column per channel, one row per pass, brighter means busier. Hover for the reading and when it was heard; click to go there.
- **Band ranges on the radio.** Fill the radio's nine PMS band-edge pairs from UK band segments or your licence's transmit ranges, so tuning and scanning stay in range on the radio itself, even with the computer off. They start from your transmit ranges and then keep your own edits as your default.
- **The same scan controls everywhere.** Start, Hold, Skip and Stop look and work the same on every tab, for the app's scan, the radio's own scan and the broadcast scan.
- **Noise reduction, also on FM.** A DNR-style filter on the app's audio that takes the hiss off weak FM signals, where the radio's own DNR doesn't work.
- **Test sound.** One press tells you whether the computer's speakers are working, when there's no audio.
- **Auto boost.** Lifts repeaters with low audio towards the level of the other channels, without lifting the noise between overs.
- **Pick the right 99.** Both memory tabs keep an activity monitor for every channel, counting **voice hits** separately from **silent hits** (beacons, carriers, data), so busy figures show where people are actually talking. Filter and sort the lists by busiest, quietest or last heard, and let the planner propose swaps group by group: busier library channels of the same band for the quietest memories, padlocked channels never touched.
- **Scan far more than 99.** The app scans a channel library of any size off the radio, tuning each channel itself.
- **Scans that listen.** "Only stop for speech" passes over beacons, carriers and data; after a conversation it waits for the reply; Monitor mode keeps cycling and logs activity without stopping.
- **Find what's out there.** Search between two frequencies (with a fast two-stage sweep) to find busy frequencies that aren't in your library yet.
- **Ready-made channel lists.** UK 2 m and 70 cm, airband (25 kHz and 8.33 kHz), marine VHF, PMR446, CB, 6 m, NOAA weather and more, one click to add.
- **Two watch lists** of favourite channels to scan on their own.
- **Broadcast band scan.** Steps through the MW and SW broadcast bands, keeps a list of the stations it finds with strength and when last heard, and imports EiBi schedules.
- **Proper memory management.** Read, edit and write all 99 memories with tags, shift and tones; keep any number of channel sets; import RT Systems and CHIRP files, export CHIRP.
- **One press for deep menu settings.** Scope spectrum/waterfall (menu 115), tuner select (menu 141) and the radio's own memory scan each sit on one tile; custom tiles put any CAT command or menu change on a button.
- **Menu profiles.** Save and apply whole groups of the 153 menu settings (e.g. "FT8", "SSB contest"), with read-back checks.
- **CW decoder.** In CW modes, received CW appears as text with the sender's speed (5–50 WPM) and pitch; it follows speed changes, stays quiet on noise, and works from the radio's USB audio.
- **Audio tools the radio doesn't have**, applied to the computer audio:
  - a noise blanker that works in every mode, FM included;
  - a squelch-tail mute that removes the burst of noise when an FM station drops;
  - CTCSS/hum and hiss filters;
  - a 5-band EQ with presets for special cases: Voice clarity, Airband AM, FM repeater, SSB, Less hiss and Bass cut;
  - recording, including only while the squelch is open.
- **Transmit from the computer, safely.** Mic routing is switched for you and put back afterwards; PTT has a timeout and refuses frequencies outside your chosen transmit range (IARU region or WG5EEK firmware).
- **See your filter.** A passband spectrum of what you're hearing, and a filter display that shows the radio's filter as set against what actually comes through.
- **Meters you can match to your radio.** S, PO, SWR, ALC, COMP, ID and VDD, with a quick calibration against the radio's own display.
- **Safe writing and full backups.** Only changed memories are written, a Test write shows what the radio really kept, and Export all saves everything in one file.
- **CAT console and macros** with a full send/receive log, for anything the buttons don't cover.
- **Phone remote.** Listen, tune, scan and (if you allow it) transmit from a phone on your own Wi-Fi; nothing goes over the internet.
- **Try it first.** Demo mode simulates an FT-991A, so you can explore everything without a radio.

## Better than the front panel

Things the radio can already do, done more easily or more safely:

- **Memories:** a full table you can sort and edit, with 12-character names, instead of turning the knob one channel at a time. CTCSS and DCS tones are written into memories reliably and read back to check.
- **Menus:** all 153 settings by name, searchable, instead of numbered items on a small screen.
- **Frequency entry:** type a frequency, or scroll and drag the digits.
- **Meters:** S, PO, SWR, ALC, COMP, ID and VDD all on screen at once, with readings in S-units, watts and volts rather than a bar.
- **Memory scan:** the app's scan records how busy each channel is, can stop only for speech and wait for replies, and shows it all on the heat map; the radio's own scan just stops on any signal.
- **AGC:** one tile steps FAST, MID, SLOW and AUTO, leaving out OFF so a strong signal can't overload the audio.
- **Transmit protection:** PTT is refused outside your transmit range and times out on its own.

## What it does

- **Radio tab**
  - Live VFO display: tune by scrolling or dragging digits, or type a frequency.
  - Band, mode and filter controls.
  - An S-meter that shows PO, SWR and ALC while transmitting.
  - A **function group** that mirrors the radio's F list (NB, DNR, NOTCH, CONT, AGC, IPO/AMP, ATU select, scope mode, memory scan and more), plus custom tiles that run your own CAT command stacks.
  - Memory scan with the **scan heat map** and channel activity history.
  - Two watch lists.
- **Computer audio**
  - Plays the radio's receive audio through the computer, using the radio's USB sound card.
  - Audio noise blanker, CTCSS and hiss filters, EQ, a passband display and recording.
- **Transmit from the computer**
  - Talk into the Mac or PC microphone, or a USB microphone. The app switches the radio to USB audio while you transmit, then puts it back.
  - A guarded PTT with a timeout.
  - A **transmit-range** setting (IARU Region 1/2/3, WG5EEK-modified firmware, or Custom). PTT is refused outside it.
- **Radio memories**
  - Read, edit and write all 99 memories in the radio's memory groups, including tags, shift and CTCSS/DCS tones.
  - Keep any number of channel sets.
  - Import RT Systems (ADMS) `.FT991A` files and CHIRP CSV files; export CHIRP CSV.
- **Channel library**
  - A larger list of channels than the radio can hold, with activity tracking.
  - A planner that suggests which memories to swap for busier library channels.
- **Radio settings and menu profiles**
  - All 153 menu items as named controls.
  - Save full backups or small profiles (e.g. "FT8", "SSB contest"), and apply them with read-back checks.
- **Phone remote** (optional)
  - Control the radio, listen, and transmit (off by default) from a phone on the same Wi-Fi.
  - The computer stays connected to the radio. Nothing goes over the internet.
- **CAT console** with a full TX/RX log and macros.
- **Demo mode**: a built-in simulated FT-991A, so you can try everything without a radio.

## Getting started

You need **Google Chrome or Microsoft Edge**; Safari and Firefox don't support Web Serial. **Python 3** is needed for the launcher and the phone remote. It is already on most Macs and Linux machines. On Windows, install it free from [python.org](https://www.python.org/downloads/) and tick **Add python.exe to PATH** on the installer's first screen; the Windows launcher tells you if it's missing.

1. Download **[Shack-Envy.zip](https://github.com/M0OAI/FT991A-Shack-Envy/raw/main/download/Shack-Envy.zip)** (always the latest version) and unzip it somewhere permanent, e.g. your Documents folder.
2. **Close RT Systems** and any other program using the radio's port.
3. Start the app with the launcher for your computer:
   - **Mac:** double-click `Start Shack Envy (Mac).command`. The first time, macOS blocks it, because it doesn't come from the App Store. To allow it (once only):
     1. In the warning, click **Done** (not Move to Bin).
     2. Open **System Settings › Privacy & Security**, scroll down to **Security**, click **Open Anyway** next to "Start Shack Envy (Mac).command" and confirm with your password.
     3. Double-click the launcher again and click **Open**.

     The Stop launcher needs the same the first time you use it. On macOS 14 or older, right-click the launcher, choose Open, then Open again.
     *Shortcut that allows every file at once:* open **Terminal**, type `xattr -dr com.apple.quarantine ` (with a space at the end), drag the Shack Envy folder onto the Terminal window and press Return.
     If the Mac offers to install the **command line developer tools**, click Install: that gives it Python 3, which the launcher needs.
   - **Windows:** `Start Shack Envy (Windows).bat`
   - **Linux:** `Start Shack Envy (Linux).sh`
4. Chrome opens `http://localhost:8991`. Click **Connect radio**. The FT-991A shows up as two ports: pick the **Enhanced** one (on a Mac, the one ending in 0). The app remembers it.
5. The baud rate is detected automatically, so menu 031 CAT RATE can be any value.
6. In the **App** tab, set **Transmit ranges** to match your radio.

Everything you set up stays in your browser on that computer. Use **App → Export all** now and then as a backup.

## Transmitting from the computer

Choose **Talk into: this computer's microphone** in the Transmit panel. While you transmit, the app sets these radio menus, then restores them when you release:

| Mode | Mic select | Port select |
|---|---|---|
| FM | 074 = REAR | 077 = USB |
| SSB | 106 = REAR | 109 = USB |
| AM | 045 = REAR | 048 = USB |
| DATA | 070 = REAR | 072 = USB |

## Phone remote

1. In the app, go to **App → Remote (phones)** and tick **Let phones on this Wi-Fi connect**. The app shows a PIN and two addresses.
2. **First time only:** on the phone, open the setup address and install the certificate as the page explains. It is made on your own computer and only works for home-network addresses.
3. Open the remote address and enter the PIN.

Transmitting from a phone is off every time the app starts. If the phone loses contact for 1.5 seconds, the radio drops back to receive.

## Known limits

- **Repeater offsets.** The radio stores only the shift direction in a memory; the offset is one setting per band (menus 080–083). Shack Envy keeps an offset for each channel and sets the band's menu whenever that channel is selected, so odd offsets (such as 1.6 MHz on 70 cm) work while the app is running. Without the app, the radio uses whatever offset was last set.
- **Erasing channels.** CAT has no erase command. The app lists the channels to erase on the radio, then checks afterwards.
- **Odd-split memories.** They are kept and shown, but can't be written over CAT.
- **Meter figures.** The radio reports its meters as raw values from 0 to 255, and Yaesu doesn't publish how these convert to watts, SWR, dB, amps, volts or S units. The bars always follow the radio's own readings. The numbers come from a default FT-991 table (the one Hamlib and FLRig use) until you match each meter to your radio with **Match radio**. Approximate figures are marked ≈. Calibrated or not, they are indications, not measurements: use a calibrated external meter where accuracy matters, such as your licence power limit or SWR.
- **Radio region.** The radio doesn't report its region version or firmware modifications, so you choose the transmit ranges yourself.

## Will it work with the original FT-991 (non-A)?

Probably in large part, but it's **unconfirmed** — if you try it, please let me know how you get on. The FT-991 and FT-991A share Yaesu's CAT command set, so CAT control (tuning, modes, memories, meters, scanning and most of the app) *should* work on the non-A. What won't carry over is the buttons tied to the FT-991A's own function (**F**) menus, which differ on the non-A. The app is built and tested only on the FT-991A, so treat the non-A as untested rather than ruled out.

## Credits

- **Mike Webb, WG5EEK**: thanks for his FT-991A firmware work that extends the transmit coverage, and for the ideas behind the phone remote and USB transmit audio.
- **Nathan, M9VGN**, who helps manage local repeaters: thanks for testing on the air, his reports and suggestions, and for checking the repeater programming on those repeaters.
- Thanks also to the other beta testers for their reports and suggestions.

## Testing and safety

What was tested, on real FT-991A radios and in automated tests, and the safety features built in (transmit limits, PMR446 power cap, time-out checks, copies before every memory write and more) are set out in the **[Test and safety report](docs/Shack-Envy-Test-and-Safety-Report.pdf)**.

## Windows says there's a virus?

Shack Envy contains no programs, only a web page, a Python script and small launchers, all readable as plain text in this repository. Antivirus tools sometimes flag *any* downloaded launcher script by its behaviour rather than its content. Versions 0.9.1 and 0.9.2 removed the patterns most likely to trigger this (a PowerShell fallback in the Windows launcher, and code in the page that machine-learning scanners mistake for a dropper), so download the zip again if you got an earlier copy. Detections ending in **!ml**, such as *Trojan:Script/Wacatac.B!ml*, are Defender's automatic guesses, not matches with known malware.

If Windows Defender still complains:

- Check what it named and which file, under **Windows Security › Virus & threat protection › Protection history**, and please report it on the [Issues](https://github.com/M0OAI/FT991A-Shack-Envy/issues) page.
- You can report a false positive to Microsoft at [microsoft.com/wdsi/filesubmission](https://www.microsoft.com/en-us/wdsi/filesubmission).
- If Defender has already quarantined `index.html`, the app opens as "Not found": restore the file from Protection history (or download again), then start the launcher.
- Don't turn off your antivirus to install it.

## Privacy

The Shack Envy app runs entirely on your own computer and sends nothing over the internet. The project's web page (m0oai.github.io/FT991A-Shack-Envy) uses [GoatCounter](https://www.goatcounter.com/), a cookie-free service that records no personal data, to count visits, downloads, guide opens and video plays.

## Disclaimer

Shack Envy is not affiliated with or endorsed by Yaesu or RT Systems. It uses only the CAT commands in Yaesu's published FT-991A CAT Operation Reference Manual, and contains no Yaesu or RT Systems code.

The transmit-range setting is a safety aid, not a licence check. You are responsible for transmitting only where your licence allows.

## Licence

Copyright © 2026 the Shack Envy authors.

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License, version 3** or (at your option) any later version. It is distributed **without any warranty**. See [LICENSE](LICENSE) for the full text.

## Support the project

Shack Envy is free. The best support is feedback: report problems and ideas on the [Issues](https://github.com/M0OAI/FT991A-Shack-Envy/issues) page, and share the link to this page with other FT-991A owners. Thank you!
