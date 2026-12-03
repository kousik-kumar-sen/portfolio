---
title: "Automated Astro Portfolio"
description: "A minimalist dark-mode personal portfolio deployed on Cloudflare Workers, designed to be updated by a local LLM workflow."
date: 2026-12-03
status: "In Progress"
tags: ["Astro", "Cloudflare Workers", "Local LLM", "Automation"]
repo: "https://github.com/kousik-kumar-sen/portfolio"
---

## Why I Built This
I wanted a fast, privacy-first personal site with zero bloat where I can share real-life engineering projects alongside my reviews of movies, web series, and books.

## How It Works
- **Data-driven profile:** Bio, skills, education, and current status live inside `profile.json`.
- **Markdown collections:** Projects, film reviews, and book notes are stored as schema-validated `.md` files.
- **Auto-deploy:** Pushing to GitHub triggers an automatic Cloudflare Workers build in under a minute.
