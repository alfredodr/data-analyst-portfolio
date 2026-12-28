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
  line([text('Marketing and Fundraising Data Analyst', { bold: true, size: 23 })], { spacing: { after: 50 } }),
  line(contact),

  heading('SUMMARY'),
  line([text('Marketing and fundraising data analyst with over four years at the University of Miami. Builds, cleans and validates campaign lists of 200,000+ constituents in SQL and Python, and creates custom ask ladders. Experienced in both digital ad tracking and donor data. Speaks English and Spanish. Open to fully remote work.')], { spacing: { line: 247 } }),

  heading('SKILLS'),
  skill('Data', 'SQL (SQL Server, joins, CTEs), Python (pandas), Excel, Blackbaud CRM, Tableau, data validation'),
  skill('Analytics', 'Google Analytics, Google Tag Manager, UTM tracking, Search Console, Microsoft Clarity, Supermetrics'),
  skill('Platforms', 'Google Ads, Facebook Ads, Twitter Ads, Simpli.fi, Semrush, Qualtrics, Cvent, Asana, ServiceNow'),

  heading('EXPERIENCE'),
  job('Founder, Automation and Web Tools', 'Aldo Digital Labs', 'Sep 2026 to present'),
  bullet('Built and launched Rolewind (rolewind.com), a web app and browser extension that checks job posts and fills in applications for the user to review and submit.'),

  job('Data Analyst II', 'University of Miami', 'Apr 2024 to Sep 2026'),
  bullet('Pulled, segmented and validated lists in SQL for about 10 campaigns a year, the largest with 200,000+ constituents: alumni, parents, faculty, staff, donors and potential donors.'),
  bullet('Delivered clean lists ready for review in 1 day, down from 5 to 6 days, by bringing SQL and Python scripts to a team that worked in Blackbaud CRM and Excel.'),
  bullet('Wrote reusable SQL that removed deceased, do-not-contact, unsubscribed and opted-out people from every campaign list.'),
  bullet('Applied a priority order (alumni, donors, parents, staff) so a person in several groups landed on one list.'),
  bullet('Chose up to 5 funds per letter from each person’s school or giving history, standardized the fund names and made sure none repeated.'),
  bullet('Built custom ask ladders from giving history, and assigned appeal codes that tie each gift to its campaign.'),
  bullet('Cleaned names, professional titles, addresses and salutations for individuals and their spouses with Python (pandas) and Excel, and left off spouses who had opted out.'),
  bullet('Prepared up to 5 segments per campaign, for appeals such as Giving Day, Giving Tuesday, Homecoming, Fall Appeal, Calendar Year End and Fiscal Year End.'),
  bullet('Caught data quality and list criteria problems before mailings went out, checked teammates’ pulls and live proofs, and trained one person on a three-person team.'),
  bullet('Built Tableau reports for my supervisor on donor count, dollars raised and causes, year over year.'),

  job('Associate Director, Digital Ad Marketing', 'University of Miami', 'Apr 2022 to Mar 2024'),
  bullet('Oversaw digital data analysis, UTM tracking and paid ad tracking for the Gables and Medical campuses.'),
  bullet('Set up and tracked Google Ads and Facebook Ads for annual campaigns, led by Homecoming and Giving Day, which raised a university-wide record of $3.2M+ from 3,200+ donors in 2022.'),
  bullet('Tracked UM License Plate requests from Google and Facebook ads through to form submission in Qualtrics.'),
  bullet('Helped set KPIs with my supervisor and stakeholders, and analyzed audiences and conversion funnels.'),

  job('Digital Marketing Specialist', 'Univista Insurance', 'Feb 2020 to Apr 2022'),
  bullet('Measured results across Google, Facebook, Microsoft, email, SEM and SEO.'),
  bullet('Built recurring reports, investigated performance issues and presented findings to stakeholders.'),

  heading('PORTFOLIO PROJECTS'),
  bullet('Touchpoints before a first gift: tested SQL with CTEs and window functions that counts contacts by channel and handles gifts with no earlier contact and contacts on the same date.'),
  bullet('Giving Day growth: compared two published 2021 totals, showed that 2022 grew by at least 160% against the updated one, and recommended which baseline to use.'),

  heading('EDUCATION AND PROFESSIONAL DEVELOPMENT'),
  line([text('Bachelor’s degree in Computer Science', { bold: true }), text(', University of Sancti Spiritus, Cuba')], { spacing: { after: 30 } }),
  line([text('CASE conferences and webinars, data visualization conferences, university data and compliance training')]),
];

const doc = new Document({
  title: 'Alfredo J Dominguez, resume', creator: 'Alfredo J Dominguez', description: 'Marketing and fundraising data analyst',
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 240, hanging: 200 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 720, bottom: 640, left: 1008, right: 1008 } } }, children }],
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(out, b));
