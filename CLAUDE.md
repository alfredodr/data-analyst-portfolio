# Portfolio of Alfredo J Dominguez

Static portfolio site, one-page resume, and seven small SQL and Python projects.

## Commands

    npm install             # docx package, for the resume
    npm run build           # src/index.template.html -> public/index.html
    npm test                # site, record checks, lists, touchpoints
    npm run resume          # public resume PDF (needs LibreOffice, soffice on PATH)
    npm run resume:private  # private resume, written to private/ (needs .env)

## File map

| Path | What it is |
|---|---|
| `src/index.template.html` | Website source. Edit this, never `public/index.html` |
| `build.py` | Puts the real SQL files into the page |
| `site.json` | Live address and repo address. The Google Tag Manager code is in the template and in `public/404.html` |
| `public/` | The only folder that is deployed |
| `resume/build.js` | Resume source |
| `projects/` | Record checks, constituent lists, fund choices, touchpoints, donor retention, Giving Day, private support (data behind the Tableau dashboard) |
| `tests/site.test.js` | Page rules match the Python rules, and the page has no private data |

## Rules

- Run `npm run build` and `npm test` after every change to the template or the SQL.
- A rule changed in `check_record.py` must also change in the template's JavaScript, with a new case in `cases.json`.
- Never invent data, results, tools or quotes. Interactive examples stay labelled as placeholders.
- Published figures need a source link, and are university-wide results.
- Numbers, dates and titles must match on the site and the resume.
- No contact details beyond email and LinkedIn in any tracked file. Never commit `.env` or `private/`.
- Plain wording, no buzzwords, no em dashes.
