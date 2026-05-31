# Getting Started

This repo is a [Claude Code](https://claude.com/claude-code) **skill** for
tailoring your resume to specific jobs, plus the working folders you need to
actually use it. Follow these steps once, then you can tailor a resume in
minutes.

## 1. Install the skill so Claude can find it

Claude Code discovers skills in a `skills/` directory. Point it at this repo:

```bash
# Personal skill (available in every project):
ln -s "$(pwd)/skills/resume-tailoring" ~/.claude/skills/resume-tailoring

# …or copy it:
cp -r skills/resume-tailoring ~/.claude/skills/resume-tailoring
```

Verify it loaded by running `/skills` in Claude Code (or asking *"what skills do
you have?"*). You should see **resume-tailoring**.

> You can also just work *inside this repo* with Claude Code — it will pick up
> `skills/resume-tailoring/SKILL.md` automatically.

## 2. Build your resume library

The skill works from a library of your existing resumes in the `resumes/` folder.

- Copy `resumes/_TEMPLATE.md` to e.g. `resumes/your-name-master.md` and fill it
  in with your real experience, **or**
- Tell Claude: *"Set up my master resume"* and paste your current resume — it
  will create the file for you.

Add any other resumes you already have (one `.md` per file). More material = better
tailoring.

## 3. Tailor your resume to a job

Save a posting in `job-descriptions/` (see the example there), then ask Claude:

> Tailor my resume for the job in `job-descriptions/acme-senior-engineer.md`

…or just paste the job description / URL straight into the chat. The skill will:

1. Read your resume library.
2. Research the company and role.
3. Propose a tailored structure (you approve it).
4. Optionally interview you to surface undocumented experience.
5. Match your experience to the role with confidence scores.
6. Generate the tailored resume into `tailored-resumes/`.

## 4. Check coverage (optional, runnable)

Want a quick, scriptable gap check between a job description and a resume?

```bash
python3 scripts/keyword_match.py \
  --job job-descriptions/example-job-description.md \
  --resume resumes/_TEMPLATE.md
```

It prints which of the posting's key terms appear in your resume, which are
missing, and an overall coverage score. Use the missing list to guide edits —
but only add things that are genuinely true.

## 5. Export to PDF / DOCX (optional)

Tailored resumes are Markdown. To export:

```bash
pandoc tailored-resumes/your-resume.md -o resume.pdf
pandoc tailored-resumes/your-resume.md -o resume.docx
```

(The skill can also generate DOCX/PDF directly if you have the `document-skills`
plugin installed.)

## Folder map

```
skills/resume-tailoring/   # the skill Claude reads (SKILL.md + references)
resumes/                   # YOUR resume library  ← fill this in
job-descriptions/          # postings you're targeting
tailored-resumes/          # generated output lands here
scripts/keyword_match.py   # runnable job-vs-resume coverage check
```

## A note on truth & privacy

- The skill **reframes and emphasizes** your real experience; it never fabricates.
- Your resumes are personal data. If you don't want them public, keep this
  repository **private**.
