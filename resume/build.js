// Builds the resume as a Word file. LibreOffice then turns it into a PDF (see package.json).
// Usage: node resume/build.js public|private output.docx
// The phone number is added only for "private", from RESUME_PHONE in .env.
const { Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat, ExternalHyperlink, BorderStyle, TabStopType } = require('docx');
const fs = require('fs');
const path = require('path');

const [, , version, out] = process.argv;
const phone = version === 'private' ? process.env.RESUME_PHONE : '';
if (version === 'private' && !phone) throw new Error('RESUME_PHONE is missing. Add it to .env.');
const site = JSON.parse(fs.readFileSync(path.join(__dirname, '../site.json'), 'utf8')).url.replace(/\/$/, '');

const NAVY = '12305C', GREY = '4C5565', WIDTH = 10224; // text width in twentieths of a point
const text = (t, o = {}) => new TextRun({ text: t, font: 'Arial', size: 20, ...o });
const link = (t, url) => new ExternalHyperlink({ link: url, children: [text(t, { color: NAVY })] });
const line = (children, o = {}) => new Paragraph({ children, ...o });

const heading = t => line([text(t, { bold: true, size: 21, color: NAVY, characterSpacing: 20 })], {
  spacing: { before: 140, after: 60 }, keepNext: true,
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: NAVY, space: 2 } },
});
const job = (title, employer, dates) => line(
  [text(title, { bold: true, size: 21 }), text(', ' + employer), text('\t' + dates, { color: GREY })],
  { spacing: { before: 90, after: 30 }, keepNext: true, tabStops: [{ type: TabStopType.RIGHT, position: WIDTH }] });
const bullet = t => line([text(t)], { numbering: { reference: 'b', level: 0 }, spacing: { after: 24, line: 247 } });
const skill = (name, list) => line([text(name + ': ', { bold: true }), text(list)], { spacing: { after: 24, line: 247 } });

const contact = [link('alfredo012017@yahoo.com', 'mailto:alfredo012017@yahoo.com')];
if (phone) contact.push(text('  |  ' + phone));
contact.push(text('  |  '), link('linkedin.com/in/alfredodominguez1', 'https://linkedin.com/in/alfredodominguez1'));
if (site) contact.push(text('  |  '), link(site.replace('https://', ''), site));

const children = [
  line([text('Alfredo J Dominguez', { bold: true, size: 40, color: NAVY })], { spacing: { after: 20 } }),
  line([text('Data Analyst, Marketing and Fundraising', { bold: true, size: 23 })], { spacing: { after: 50 } }),
  line(contact),

  heading('SUMMARY'),
  line([text('Marketing and fundraising data analyst with over four years at the University of Miami. Builds, cleans and validates campaign lists of 200,000+ constituents in SQL and Python. Experienced in digital ad tracking and donor data. Speaks English and Spanish. Open to fully remote work.')], { spacing: { line: 247 } }),

  heading('SKILLS'),
  skill('Data', 'SQL (SQL Server, joins, CTEs, aggregations), relational databases, Python (pandas), Blackbaud CRM'),
  skill('Reporting', 'Tableau, Excel (PivotTables, formulas), KPI reporting, data validation, Supermetrics'),
  skill('Analytics', 'Google Analytics (GA4), Google Tag Manager, UTM tracking, Search Console, Clarity, PostHog'),
  skill('Platforms', 'Google Ads, Facebook Ads, Twitter Ads, Simpli.fi, Semrush, Qualtrics, Cvent, Asana, ServiceNow'),

  heading('EXPERIENCE'),
  job('Founder, Automation and Web Tools', 'Aldo Digital Labs', 'Sep 2026 to present'),
  bullet('Built and launched Rolewind (rolewind.com), a web app and browser extension that checks job posts and fills in applications for the user to review and submit. Tracks site use with PostHog.'),

  job('Data Analyst II', 'University of Miami', 'Apr 2024 to Sep 2026'),
  bullet('Pulled, segmented and validated lists in SQL for about 10 campaigns a year, the largest with 200,000+ constituents: alumni, parents, faculty, staff, donors and potential donors.'),
  bullet('Delivered clean lists ready for review in 1 day instead of 5 or 6, by bringing SQL and Python scripts to a team that worked in Blackbaud CRM and Excel.'),
  bullet('Analyzed giving in SQL by fiscal year, campaign, appeal and designation, and donor retention across fiscal years, with event registrations filtered out of the gift data.'),
  bullet('Wrote reusable SQL that removed deceased, do-not-contact, unsubscribed and opted-out people from every list.'),
  bullet('Followed each campaign’s data criteria, set by stakeholders, including up to 5 funds per letter, and made sure fund names were consistent and never repeated.'),
  bullet('Cleaned names, professional titles and addresses, and built addressees and salutations, for individuals and their spouses with Python (pandas) and Excel, and left off spouses who had opted out.'),
  bullet('Built custom ask ladders from giving history and up to 5 segments per campaign, for appeals such as Giving Day, Giving Tuesday, Homecoming, Fall Appeal, Calendar Year End and Fiscal Year End.'),
  bullet('Caught data and criteria problems before mailings by reviewing requests and live proofs. Trained a new hire.'),
  bullet('Built Tableau reports to analyze year over year performance and suggest changes for future campaigns.'),

  job('Associate Director, Digital Ad Marketing', 'University of Miami', 'Apr 2022 to Mar 2024'),
  bullet('Oversaw digital data analysis, UTM tracking and paid ad tracking for the Gables and Medical campuses.'),
  bullet('Set up and tracked Google Ads and Facebook Ads for annual campaigns, led by Homecoming and Giving Day, which raised a university-wide record of more than $3.2 million from 3,200+ donors in 2022.'),
  bullet('Main contact for ad tracking. Set up full lead tracking from database to Google, Facebook and Twitter Ads.'),
  bullet('Created landing pages and tracked website activity with Google Analytics (GA4) and Google Tag Manager.'),
  bullet('Tracked UM License Plate requests from Google and Facebook ads through to form submission in Qualtrics.'),
  bullet('Helped set KPIs with my supervisor and stakeholders, and analyzed audiences and conversion funnels.'),

  job('Digital Marketing Specialist', 'Univista Insurance', 'Feb 2020 to Apr 2022'),
  bullet('Measured results across Google, Facebook, Microsoft, email, SEM and SEO.'),
  bullet('Created landing pages and tracked website activity with Google Analytics (GA4) and Google Tag Manager.'),
  bullet('Built recurring reports, investigated performance issues and presented findings to stakeholders.'),

  heading('PORTFOLIO PROJECTS'),
  bullet('Touchpoints before a first gift: tested SQL with CTEs and window functions that counts contacts by channel.'),
  bullet('Giving Day growth: compared two published 2021 totals and recommended which one to use.'),

  heading('EDUCATION AND PROFESSIONAL DEVELOPMENT'),
  line([text('Bachelor’s degree in Computer Science', { bold: true }), text(', University of Sancti Spiritus, Cuba')], { spacing: { after: 30 } }),
  line([text('CASE conferences and webinars, data visualization conferences, university data and compliance training')]),
];

const doc = new Document({
  title: 'Alfredo J Dominguez, resume', creator: 'Alfredo J Dominguez', description: 'Marketing and fundraising data analyst',
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 240, hanging: 200 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 560, bottom: 480, left: 1008, right: 1008 } } }, children }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(out, b));
