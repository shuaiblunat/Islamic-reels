// Draws each caption page to a PNG. Fails if text reaches above the safe zone (too much text for one scene).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const { jobs, top } = JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch(), p = await b.newPage({ javaScriptEnabled: true });
  let failed = '';
  for (const j of jobs) {
    await p.setViewportSize({ width: j.w, height: j.h });
    await p.setContent(fs.readFileSync(j.html, 'utf8'));
    await p.evaluate(() => document.fonts.ready);
    if (j.background) await p.addStyleTag({ content: `body{background:${j.background}!important}` });
    const y = await p.evaluate(() => { const e = document.getElementById('in'); return e ? e.getBoundingClientRect().top : null; });
    if (y !== null && y < top) failed += `too much text for one scene (${require('path').basename(j.html)})\n`;
    await p.screenshot({ path: j.png, omitBackground: true });
  }
  await b.close();
  if (failed) { process.stderr.write(failed); process.exit(1); }
})();
