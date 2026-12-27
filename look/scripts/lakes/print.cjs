// The plate as a 24 by 18 inch PDF. Run: node scripts/lakes/print.cjs OUT/where-the-water-moved.html   Needs Playwright.
const { chromium } = require('playwright'), path = require('path'), f = path.resolve(process.argv[2]);
(async () => { const b = await chromium.launch(), p = await b.newPage(); await p.goto('file://' + f); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => dispatchEvent(new Event('beforeprint'))); await p.pdf({ path: f.replace(/html$/, 'pdf'), width: '24in', height: '18in', printBackground: true, preferCSSPageSize: true }); await b.close(); })();
