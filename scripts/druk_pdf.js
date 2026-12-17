// Drukt een HTML-bestand af als A4-PDF met Chromium (Playwright).
// Gebruik: node scripts/druk_pdf.js <html> <pdf> omslag|body [voettekst-html]
const { chromium } = require('playwright');
const { pathToFileURL } = require('url');
(async () => {
  const [html, pdf, soort, voet] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(pathToFileURL(html).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const opties = { path: pdf, format: 'A4', printBackground: true };
  if (soort === 'omslag') {
    Object.assign(opties, { margin: { top: '0', bottom: '0', left: '0', right: '0' }, pageRanges: '1' });
  } else {
    Object.assign(opties, { displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: voet || '<span></span>',
      margin: { top: '20mm', bottom: '20mm', left: '18mm', right: '18mm' } });
  }
  await page.pdf(opties);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
