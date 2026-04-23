# Shipping with Claude Code

Slides and speaker notes for a ~30 min talk on Claude Code harness, habits, and hacks.

Web version: https://aightmunam.github.io/claude-code-harness-engineering-talk/ (rendered by Marp from the presenterm source on every push to `master`).

## Files

- `claude-code-talk.md` — the slide deck (presenterm source of truth)
- `gifs/` — image assets referenced by the deck
- `scripts/build_slides.py` — converts the presenterm deck to Marp for the web build
- `.github/workflows/deploy-slides.yml` — GitHub Pages build + deploy

## Running the slides

The deck is written for [presenterm](https://github.com/mfontanini/presenterm), a terminal-based slide tool.

Install it:

```bash
# macOS
brew install presenterm

# cargo (any platform)
cargo install presenterm
```

Present the deck:

```bash
presenterm claude-code-talk.md
```

Export to PDF:

```bash
presenterm --export-pdf claude-code-talk.md
```

### Controls

- `→` / `l` / space — next slide (or reveal next pause)
- `←` / `h` — previous slide
- `g` — jump to slide
- `q` — quit
- `?` — help

Full keybindings and config: [presenterm docs](https://mfontanini.github.io/presenterm/).
