import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node-tools/node_modules/playwright');
import fs from 'node:fs';
const [, , fontPath, text, out, feat] = process.argv;
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1800, height: 500 } });
fs.writeFileSync(out + '.html', `<html><head><style>@font-face{font-family:A;src:url(file://${fontPath})}
html,body{margin:0;background:transparent}
#t{position:absolute;left:0;top:0;width:1800px;height:500px;font:200px/500px A;text-align:center;direction:rtl;color:#000;font-feature-settings:${feat || 'normal'}}
#b{position:absolute;left:0;top:0;width:1800px;height:500px;font:200px/500px A;text-align:center;direction:rtl;color:transparent}
#b span{display:inline-block;width:1px;height:1px;vertical-align:baseline;background:#f00}
</style></head><body><div id=t>${text}</div><div id=b>${text}<span id=m></span></div></body></html>`);
await p.goto('file://' + out + '.html');
await p.evaluate(async () => { await document.fonts.load('200px A'); await document.fonts.ready; });
const base = await p.evaluate(() => document.getElementById('m').getBoundingClientRect().top);
await p.evaluate(() => { document.getElementById('b').remove(); });
await p.screenshot({ path: out, omitBackground: true });
console.log('baseline', base);
await b.close();
