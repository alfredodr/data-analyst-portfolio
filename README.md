# Alfredo J Dominguez: data analyst portfolio

Marketing and fundraising data analyst. I build and check campaign lists of 200,000+ constituents with SQL, Python, Excel and Tableau.

[Live site](https://alfredojdominguez.com) · [LinkedIn](https://linkedin.com/in/alfredodominguez1) · [Resume (PDF)](public/Alfredo_Dominguez_Resume.pdf)

## Projects

| Project | Question | What it shows |
|---|---|---|
| [Record checks](projects/record-checks) | Is this record ready to mail, and how should the envelope name a person and their spouse? | Python rules for names, titles, couples, addresses and salutations, with 57 test cases. A pandas script runs them on a whole list |
| [Constituent lists](projects/constituent-lists) | How do you give each person one list, and each couple one letter? | SQL with CTEs, `ROW_NUMBER` and exclusion rules, with one test per situation |
| [Fund choices](projects/fund-choices) | Which funds should one letter offer? | Python that standardizes fund names, orders them by school or giving history, and never repeats one |
| [Touchpoints](projects/touchpoints) | How many times is a donor contacted before a first gift, and which channel comes last? | SQL window functions, a stated rule for ties, and donors with no earlier contact kept in |
| [Donor retention](projects/donor-retention) | Who is new, retained, reactivated or lapsed each fiscal year, and what is the retention rate? | SQL with CTEs, `LAG` and a self join, with fiscal year boundaries tested |
| [Giving Day growth](projects/giving-day) | How much did the University of Miami's Giving Day grow, and which 2021 total should it be compared with? | Conflicting published figures, each with its source link, a recommendation and a small [Tableau chart](https://public.tableau.com/views/UniversityofMiamiGivingDayresults/GivingDaymorethandoubledinayear) |
| [Private support](projects/private-support) | How does private support at the University of Miami compare with 38 peers? | A [Tableau dashboard](https://public.tableau.com/views/PrivatesupportattheUniversityofMiamiand38peers/PrivatesupportMiamiandpeers) with menus for university and measure, and the tested pandas script that prepares its public data |

The SQL and Python were written for this portfolio. They contain no university data, table names or codes. Test records are made up. The Giving Day and private support figures are public and university-wide.

The SQL runs on SQLite, so anyone can test it without a database server. For SQL Server, `LENGTH` becomes `LEN` and `:campaign` becomes `@campaign`.

## Run it

Needs Node 22 or newer and Python 3.10 or newer.

    npm install
    pip install -r requirements.txt
    npm test                              # page, resume and project tests
    python projects/giving-day/run.py     # prints the Giving Day results
    cd projects/record-checks && python clean_list.py sample_list.csv output   # cleans the made-up sample list

## Website

One HTML file, no framework. Vercel serves the `public` folder as it is.

    npm run build      # src/index.template.html -> public/index.html
    npm run resume     # resume/build.js -> public/Alfredo_Dominguez_Resume.pdf (needs LibreOffice)

Edit `src/index.template.html`, not `public/index.html`. The build puts the real SQL files into the page, and the tests check that the page's JavaScript rules give the same answers as the Python ones. `site.json` holds the live address. Visits are counted with Google Analytics through Google Tag Manager. `src/preview.html` is the source of the sharing image.
