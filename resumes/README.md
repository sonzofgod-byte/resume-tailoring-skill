# Your Resume Library

This folder is your **resume library** — the source of truth the skill draws from
when tailoring resumes to specific jobs. The skill reads **every `.md` file** in
here.

## Getting started

1. Copy `_TEMPLATE.md` to a new file named after yourself, e.g.:
   ```bash
   cp _TEMPLATE.md jane-doe-master.md
   ```
   (Or just tell Claude: *"Set up my master resume"* and paste your current
   resume — Claude will create the file for you.)
2. Fill it in with your **real** experience. Be thorough; the library can be long.
3. Add any other existing resumes you have (one `.md` file each). More resumes =
   more raw material for the skill to match against.

## Notes

- Files starting with `_` (like `_TEMPLATE.md`) are scaffolding — keep or delete.
- Keep everything truthful. The skill reframes and emphasizes, but never fabricates.
- Your resumes contain personal data. If you don't want them public, keep this
  repository private (see the note in the top-level README).
