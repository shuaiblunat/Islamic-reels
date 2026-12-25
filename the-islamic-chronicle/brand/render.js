// Renders the SVGs listed in render-jobs.json to PNG (transparent where the SVG has no background).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(path.join(__dirname, 'render-jobs.json')));
  const b = await chromium.launch(), p = await b.newPage();
  for (const j of jobs) {
    await p.setViewportSize({ width: j.w, height: j.h });
    await p.setContent('<style>html,body{margin:0}svg{display:block}</style>' + fs.readFileSync(j.svg, 'utf8'));
    await p.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(j.png), { recursive: true });
    await p.screenshot({ path: j.png, omitBackground: true });
  }
  await b.close();
  fs.unlinkSync(path.join(__dirname, 'render-jobs.json'));
  console.log('rendered', jobs.length);
})();
