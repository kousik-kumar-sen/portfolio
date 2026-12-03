# --- Local LLM Configuration ---
# Ollama default:    http://localhost:11434/v1/chat/completions
# LM Studio default: http://localhost:1234/v1/chat/completions
$ApiUrl = "http://localhost:11434/v1/chat/completions"
$Model  = "llama3.2"

$today = Get-Date -Format "yyyy-MM-dd"

Write-Host "`n=== Portfolio Local AI Publisher ===" -ForegroundColor Cyan
Write-Host "1) Project"
Write-Host "2) Movie / Web Series Review"
Write-Host "3) Book Review"
$choice = Read-Host "Choose category (1-3)"

switch ($choice) {
    "1" {
        $folder = "src\content\projects"
        $schemaGuide = @"
Output ONLY raw Markdown with YAML frontmatter matching this exact schema:
---
title: "Project Name"
description: "One-sentence summary."
date: $today
status: "In Progress" # Must be one of: "In Progress", "Completed", "Idea"
tags: ["Tag1", "Tag2"]
---

## Overview
Write clean, authentic first-person notes based strictly on the user's input.
"@
    }
    "2" {
        $folder = "src\content\reviews"
        $schemaGuide = @"
Output ONLY raw Markdown with YAML frontmatter matching this exact schema:
---
title: "Movie or Series Title"
type: "Movie" # Must be strictly "Movie" or "Web Series"
year: 2024
rating: 8.5 # Number from 1 to 10
genre: ["Genre1", "Genre2"]
date: $today
verdict: "One-sentence honest takeaway."
---

## What Stood Out
Write clean, authentic first-person reflections based strictly on the user's input.
"@
    }
    "3" {
        $folder = "src\content\books"
        $schemaGuide = @"
Output ONLY raw Markdown with YAML frontmatter matching this exact schema:
---
title: "Book Title"
author: "Author Name"
rating: 8.5 # Number from 1 to 10
date: $today
verdict: "One-sentence honest takeaway."
---

## Key Takeaways
Write clean, authentic first-person reflections based strictly on the user's input.
"@
    }
    default {
        Write-Host "Invalid choice. Exiting." -ForegroundColor Red
        exit 1
    }
}

$notes = Read-Host "`nEnter your rough notes (title, rating/status, thoughts)"
if ([string]::IsNullOrWhiteSpace($notes)) {
    Write-Host "No notes provided. Exiting." -ForegroundColor Red
    exit 1
}

$systemPrompt = @"
You are a markdown formatter for Kousik's personal portfolio.
Convert the user's rough notes into a well-written, authentic first-person Markdown post.
Do not wrap the output in code fences (no ```markdown or ```).
Do not invent facts not implied by the notes.
$schemaGuide
"@

$payload = @{
    model = $Model
    temperature = 0.4
    messages = @(
        @{ role = "system"; content = $systemPrompt },
        @{ role = "user"; content = $notes }
    )
} | ConvertTo-Json -Depth 5

Write-Host "`nGenerating Markdown via local LLM ($Model)..." -ForegroundColor Yellow

try {
    $response = Invoke-RestMethod -Uri $ApiUrl -Method Post -ContentType "application/json; charset=utf-8" -Body $payload
    $markdown = $response.choices[0].message.content.Trim()
    # Strip accidental code fences if the model adds them
    $markdown = $markdown -replace '^```[a-zA-Z]*\r?\n', '' -replace '\r?\n```$', ''
}
catch {
    Write-Host "Failed to reach local LLM at $ApiUrl. Make sure Ollama or LM Studio is running." -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor DarkGray
    exit 1
}

# Extract title to build filename slug
if ($markdown -match '(?m)^title:\s*["'']?(.+?)["'']?\s*$') {
    $slug = $Matches[1].ToLower() -replace '[^a-z0-9]+', '-' -replace '^-|-$', ''
} else {
    $slug = "entry-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
}

$filePath = Join-Path $folder "$slug.md"
$markdown | Set-Content -Path $filePath -Encoding UTF8

Write-Host "`n--- Saved to $filePath ---" -ForegroundColor Green
Write-Host $markdown
Write-Host "----------------------------------------`n" -ForegroundColor Green

$publish = Read-Host "Run build check and push live to GitHub? (y/n)"
if ($publish -eq "y") {
    npm run build
    if ($LASTEXITCODE -eq 0) {
        git add $filePath
        git commit -m "Publish: $slug"
        git push
        Write-Host "`nLive! Cloudflare Workers will update in ~45 seconds." -ForegroundColor Cyan
    } else {
        Write-Host "`nBuild failed due to frontmatter formatting. Fix $filePath before pushing." -ForegroundColor Red
    }
} else {
    Write-Host "Kept locally at $filePath without pushing." -ForegroundColor Yellow
}
