# Bright Path Bible

A small, offline-friendly Windows reading companion built with PowerShell 5.1 and WPF. The daily verse is picked from a bundled selection of public-domain King James Version (KJV) verses and stays the same for the day.

## Run

Double-click **Launch Bright Path Bible.bat**. The launcher starts only Bright Path Bible using the built-in Windows PowerShell 5.1 host and WPF; it does not depend on or launch another app. No package installation, account, network access, or paid service is needed.

If Windows blocks the downloaded files, use **Properties > Unblock** on the launcher and script before opening them.

## What it does

- Shows a daily KJV verse, selected locally from the bundled verses.
- Records a date, book, and inclusive chapter range for each reading.
- Shows unique chapters read out of all 1,189 Bible chapters, with chapter-level progress for all 66 books.
- Tracks the current and longest streak by reading date. Logging more than once on the same day still counts as one streak day.
- Lists saved readings newest first.

Readings are stored only on this computer at `%LOCALAPPDATA%\BrightPathBible\reading-data.json`. The reading log starts empty; add a chapter on the Today page to begin. Progress counts unique chapters, so logging a chapter again will not inflate completion.
