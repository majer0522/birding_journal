// 用內建 Chromium 檢查照片版遊記：錯誤訊息、是否超出畫面、壞圖、明星鳥順序、★ 連結、放大檢視，並截圖。
// 用法：node check_page.js /絕對路徑/index.html /截圖資料夾
const { chromium } = require('playwright');
(async () => {
  const [file, outDir] = process.argv.slice(2);
  const b = await chromium.launch();
  for (const [w, h, tag] of [[1280, 800, 'desktop'], [400, 860, 'phone']]) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()) });
    await p.goto('file://' + file, { waitUntil: 'load' });
    await p.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'));
    await p.waitForTimeout(800);
    await p.evaluate(() => Promise.all([...document.images].filter(i => i.getAttribute('src')).map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r }))));
    const info = await p.evaluate(() => ({
      overflow: document.documentElement.scrollWidth > innerWidth,
      background: getComputedStyle(document.body).backgroundColor,
      images: document.images.length,
      brokenImages: [...document.images].filter(i => i.getAttribute('src') && !i.naturalWidth).map(i => i.getAttribute('src').slice(0, 60)),
      stars: [...document.querySelectorAll('#starcards h3')].map(h => h.firstChild.textContent.trim()).join('、'),
      starLinks: document.querySelectorAll('.chips a[href^="#s-"]').length,
      tinyText: [...document.querySelectorAll('body *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 13).length,
    }));
    if (tag === 'desktop') {
      const first = await p.$('#starcards img');
      if (first) { await first.click(); await p.waitForTimeout(200); info.lightbox = await p.evaluate(() => document.getElementById('lb').open); await p.keyboard.press('Escape'); }
    }
    console.log(tag, JSON.stringify({ errs, ...info }));
    if (outDir) {
      await p.screenshot({ path: `${outDir}/${tag}-top.png` });
      for (const id of tag === 'desktop' ? ['trip', 'stars'] : ['trip']) {
        await p.evaluate(i => document.getElementById(i).scrollIntoView(), id);
        await p.waitForTimeout(200);
        await p.screenshot({ path: `${outDir}/${tag}-${id}.png` });
      }
    }
    await p.close();
  }
  await b.close();
})();
