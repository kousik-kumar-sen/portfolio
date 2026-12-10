---
title: "Auto-LRC — Multilingual AI Synced-Lyrics Pipeline"
description: "An open-source CLI and forced-alignment engine that turns plain lyrics and local audio into frame-accurate .lrc files across 1,100+ languages using Meta MMS_FA, PyTorch CUDA, FFmpeg, and LRCLIB."
date: 2026-12-07T12:00:00Z
status: "Completed"
tags: ["Python", "PyTorch", "MMS_FA", "FFmpeg", "Open Source", "LRCLIB"]
repo: "https://github.com/kousik-kumar-sen/auto-lrc"
---

## Why I Built This
Open lyrics databases like [LRCLIB](https://lrclib.net) still miss time-synced `.lrc` files for a huge amount of regional, indie, and non-English music. Manual syncing works for one song, but it gets repetitive fast.

I built **Auto-LRC** so anyone can take a local audio file and plain lyrics in almost any language, align the vocals directly against the acoustic waveform on their own machine, and export clean `.lrc` files — completely free, local-first, and with no paid APIs.

## Pipeline Architecture
```text
Audio (.mp3 / .flac / .wav) + Plain Lyrics (.txt)
        |
        v
  FFmpeg Pipe (16 kHz Mono float32 PCM — zero temp WAV files)
        |
        v
  Uroman Normalizer (Auto Unicode script detection + 1,100+ languages)
        |
        v
  Meta MMS_FA Acoustic Model (30s overlapping chunks for low VRAM)
        |
        v
  CTC Forced Alignment (Wildcard '*' tokens absorb intros & solos)
        |
        v
  Post-Processing (Offset, Gap Markers, Word-Level LRC, Confidence Check)
        |
        v
  Synced .lrc Output --> Optional LRCLIB Proof-of-Work Publisher
```

## Key Engineering Highlights
- **1,100+ Languages Out of the Box:** Automatic Unicode script detection across 17 scripts (including Bengali, Devanagari, Tamil, Arabic, Cyrillic, Japanese, Korean, and Chinese) plus a `--lang` ISO 639-3 override.
- **Low-VRAM Chunked Inference:** Streams audio directly through FFmpeg into 30-second overlapping windows so 4 GB laptop GPUs (tested on an NVIDIA RTX 3050 Laptop GPU) stay fast and responsive, with automatic CPU fallback.
- **Line & Word-Level Enhanced LRC:** Outputs standard `[mm:ss.xx]` timestamps or karaoke-ready `<mm:ss.xx>` word-by-word timestamps (`--word-level`).
- **Quality-of-Life Post-Processing:** Automatically inserts instrumental break markers on long solos (`--gap-sec`), normalizes centisecond rounding, and prints a per-line confidence report flagging tricky lines for quick manual review.
- **Batch Mode & Standalone LRCLIB Uploader:** Sync an entire album folder while loading the 1.18 GB model only once, then verify and publish directly to LRCLIB using its SHA-256 proof-of-work API (`--dry-run` included).

## Quick Usage
```bash
# Align a single track (auto-detects script & GPU/CPU)
auto-lrc align --audio "song.mp3" --lyrics "lyrics.txt" --gap-sec 12

# Batch-align an entire folder of matching <song>.mp3 + <song>.txt pairs
auto-lrc batch ./album --gap-sec 12

# Validate and publish to LRCLIB
auto-lrc publish --track "Song Title" --artist "Artist Name" --audio "song.mp3" --lrc "song.lrc" --dry-run
```

## Live Proof
This alignment engine powers real-world multilingual Indian synced-lyrics contributions (Bengali, Hindi, and more) published to LRCLIB and archived openly in my [synced-lyrics-archive](https://github.com/kousik-kumar-sen/synced-lyrics-archive) repository.