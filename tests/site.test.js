// Checks the public page, the resume and the repo. Run with: npm test
const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const root = path.join(__dirname, '..');
const read = f => fs.readFileSync(path.join(root, f), 'utf8');
const page = read('public/index.html');
const plain = page.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');

// The record checker on the page must give the same answers as projects/record-checks/check_record.py.
const code = page.slice(page.indexOf('const SUF='), page.indexOf('window.checkRecord=check'));
const check = new Function(code + ';return check')();
const data = JSON.parse(read('projects/record-checks/cases.json'));
for (const c of data.cases)
  test('page rules: ' + c.n, () => {
    const got = check({ ...data.base, ...c.r });
    for (const p of ['name', 'spouse']) got[p] = got[p] && Object.values(got[p]);
    for (const k in c) if (k in got) assert.deepStrictEqual(got[k], c[k], k);
  });

test('the ask ladder runs from the highest amount to the lowest', () => {
  const code = page.match(/const nice=[\s\S]*?const amounts=.*\n/)[0];
  const ask = new Function('given', 'last', 'const $=()=>({value:last});' + code + 'return amounts()');
  assert.deepStrictEqual(ask(0, 100), [100, 50, 25]);
  assert.deepStrictEqual(ask(1, 100), [200, 150, 100]);
  for (let g = 25; g <= 1000; g += 25) { const [a, b, c] = ask(1, g); assert.ok(a > b && b > c, 'last gift ' + g); }
});

const PHONE = /(?<![\d.-])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)/;
test('no unfilled markers on the page', () => assert.ok(!/__[A-Z]+__/.test(page)));
test('files on the page exist in public', () => {
  for (const [, f] of page.matchAll(/(?:href="|url\()\/([\w.\/-]+)/g)) assert.ok(fs.existsSync(path.join(root, 'public', f)), f);
});
test('the page loads nothing from other sites except Google Tag Manager', () => {
  assert.ok(!/<script[^>]+src=|<img[^>]+src="http|@import|url\(["']?http|<link[^>]+rel="(?:stylesheet|preload)"[^>]+href="http/.test(page.replace('<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T3G4G294"></script>', '')));
});
test('structured data is valid JSON', () => {
  assert.strictEqual(JSON.parse(page.match(/ld\+json">([\s\S]*?)<\/script>/)[1]).mainEntity['@type'], 'Person');
});
test('no private files or phone numbers in the repo', () => {
  const files = execFileSync('git', ['ls-files', '-co', '--exclude-standard'], { cwd: root, encoding: 'utf8' }).split('\n').filter(Boolean);
  for (const f of files) {
    assert.ok(!/(^|\/)(\.env|private\/|PROMPT\.md|CLAUDE\.local\.md)/.test(f), f + ' must not be in the repo');
    if (!/\.(pdf|docx|woff2|png)$|package-lock/.test(f) && fs.existsSync(path.join(root, f))) assert.ok(!PHONE.test(read(f)), 'phone number in ' + f);
  }
});

const MATCH = ['200,000+ constituents', 'about 10 campaigns a year', 'in 1 day instead of 5 or 6', 'Sep 2026 to present', 'Apr 2024 to Sep 2026', 'Apr 2022 to Mar 2024', 'Feb 2020 to Apr 2022',
  'Founder, Automation and Web Tools', 'Data Analyst II', 'Associate Director, Digital Ad Marketing', 'Digital Marketing Specialist',
  'a web app and browser extension that checks job posts and fills in applications for the user to review and submit',
  'Helped set KPIs with my supervisor and stakeholders', 'Python (pandas)', 'Blackbaud CRM',
  'data criteria, set by stakeholders', 'suggest changes for future campaigns', 'landing pages', 'Google Analytics (GA4)', 'full lead tracking',
  'donor retention across fiscal years', 'Tracks site use with PostHog', 'linkedin.com/in/alfredodominguez1', 'alfredo012017@yahoo.com', '3,200'];
test('the Word resume matches the page and has no phone number', async () => {
  const zip = await require('jszip').loadAsync(fs.readFileSync(path.join(root, 'resume/Alfredo_Dominguez_Resume.docx')));
  const text = (await zip.file('word/document.xml').async('string')).replace(/<w:tab\/>/g, ' ').replace(/<\/w:p>/g, '\n').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&');
  assert.ok(!PHONE.test(text));
  for (const m of MATCH) { assert.ok(text.includes(m), 'resume is missing: ' + m); assert.ok(plain.includes(m), 'page is missing: ' + m); }
});

let pdf = null;
try { pdf = execFileSync('pdftotext', ['-layout', path.join(root, 'public/Alfredo_Dominguez_Resume.pdf'), '-'], { encoding: 'utf8' }); } catch { /* not installed */ }
test('the public PDF is one page, has no phone number and matches', { skip: pdf === null && 'pdftotext is not installed' }, () => {
  assert.strictEqual(pdf.split('\f').length, 2);
  assert.ok(!PHONE.test(pdf));
  const flat = pdf.replace(/\s+/g, ' ');
  for (const m of MATCH) assert.ok(flat.includes(m), 'PDF is missing: ' + m);
});

test('every page loads Google Tag Manager once, right after <head>', () => {
  for (const f of ['public/index.html', 'public/404.html']) {
    const html = fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
    assert.match(html, /<head>\r?\n<script async src="https:\/\/www\.googletagmanager\.com\/gtm\.js\?id=GTM-T3G4G294"><\/script>/, f);
    assert.equal(html.split('googletagmanager.com').length, 2, f);
    const consent = html.indexOf("gtag('consent', 'default', {analytics_storage: 'denied'");
    assert.ok(consent > 0 && consent < html.indexOf("gtag('js'"), f + ': the Europe cookie setting must come before the tag starts');
    assert.ok(!/posthog\.(init|com)/.test(html), f + ' still has the PostHog code');
  }
});

test('links to other sites and the resume open in a new tab', () => {
  for (const [a] of page.matchAll(/<a [^>]*href="(?:https?:|\/Alfredo)[^>]*>/g)) assert.match(a, /target="_blank" rel="noopener"/, a);
  for (const [a] of page.matchAll(/<a [^>]*href="(?:#|mailto:)[^>]*>/g)) assert.ok(!a.includes('target='), a);
});
