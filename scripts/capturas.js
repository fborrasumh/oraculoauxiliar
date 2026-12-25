// Fotogramas del vídeo de un tema. Uso: node scripts/capturas.js presentaciones/x.html carpeta '[[diapo,punto,todos],…]'
const {chromium} = require('playwright'), path = require('path'), {pathToFileURL} = require('url');
(async () => {
  const [, , pagina, sale, plan] = process.argv, b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1.5});
  await p.goto(pathToFileURL(path.resolve(pagina)).href, {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  for (const [n, [d, k, todos]] of JSON.parse(plan).entries()) {
    await p.evaluate(([d, k, t]) => cuadro(d, k, t), [d, k, todos]);
    const sobra = await p.evaluate(() => { const x = document.querySelector('.d.on'); return x.classList.contains('portada-d') ? 0 : x.getBoundingClientRect().bottom - 690; });
    if (sobra > 0) { console.error(`${pagina}: la diapositiva ${d + 1} no cabe en el vídeo (sobran ${Math.round(sobra)} px)`); process.exit(1); }
    await p.screenshot({path: path.join(sale, String(n).padStart(3, '0') + '.png')});
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
