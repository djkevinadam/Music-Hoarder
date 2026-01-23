# Music-Hoarder
A Simple Open Source App For DJ's To Inject New Songs


🎧 MUSIC HOARDER — Requirements / Scope
🎯 Purpose

A lightweight DJ “front office” app for managing a single flat DJ library folder, while keeping playlists (crates) stable, portable, and DAW/DJ-software friendly.

This solves:

Broken paths in Serato / Rekordbox / Traktor

Messy Downloads folder workflows

Duplicate files & ghost tracks

Accidental drag-from-wrong-folder mistakes

🧠 Core Philosophy

One physical DJ library folder

No subfolders

Playlists are references (m3u8), not copies

Files are moved once, never duplicated

Everything stays readable by DJ software

📦 Core Features (MVP)
1️⃣ DJ Library Folder (Global)

User selects one DJ Library folder

All imported audio files are moved here

Folder path is:

Saved automatically (config file)

Restored on app startup

Displayed subtly in UI

Flat structure only (no subfolders)

2️⃣ Drag & Drop Import

Drag audio files into the app

Supported formats:

.mp3, .wav, .flac, .aiff, .aac

On drop:

Files are moved (not copied)

Moved into DJ Library folder

Playlist entry is written (.m3u8)

3️⃣ Automatic Playlist Creation

If no playlist is selected:

A new playlist is auto-created

Name format: DD-MM-YY

If name exists → DD-MM-YY-2, -3, etc

Mimics Serato Crates behavior

4️⃣ Playlist System

Playlists are .m3u8 files

Stored separately from audio files

Playlist contains absolute paths

Playlist view:

Reads .m3u8

Displays metadata (Artist – Title)

Does not display file paths

5️⃣ Deduplication (Playlist-Level)

Prevent duplicate entries in playlist

Same file path cannot be added twice

6️⃣ Filename Collision Safety

If file already exists in DJ Library:

Auto-rename:

Track.wav

Track (1).wav

Track (2).wav

Never overwrite existing audio

7️⃣ Click-to-Clear Workflow

Clicking empty UI space:

Clears playlist selection

Returns to “Drop tracks here”

No modal lock-in

Fast keyboard/mouse flow

8️⃣ Playlist Management

Create playlist manually

Delete playlist:

Confirmation dialog (Yes / No)

Does NOT delete audio files

Delete button disabled when no playlist selected

🎨 UI / UX Requirements
Left Panel

Dark background (Spotify-style)

Playlist list:

Hover highlight

Selected highlight

Buttons at bottom:

Delete Playlist

Create Playlist

Set DJ Library Folder

DJ Library path shown subtly under buttons

Right Panel

Two states (stacked):

Drop Area

Large dashed border

Full height

Click clears playlist

Playlist View

Track list

Metadata display

⚙ Configuration / Persistence

Config file (JSON):

DJ Library path

Loaded on startup

Updated when user changes folder

🚫 Explicit Non-Goals (Important)

❌ No database

❌ No subfolders

❌ No waveform / playback

❌ No tag editing

❌ No DJ software lock-in

❌ No cloud / sync / account system

🧪 Intended Users

DJs

Music hoarders

Anyone using:

Serato

Rekordbox

Traktor

Ableton DJ sets

🧩 Tech Notes (for dev friend)

Python

PySide6 (Qt)

Mutagen (metadata)

.m3u8 playlists

Cross-platform friendl
