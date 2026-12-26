/* Prueba de extremo a extremo en Chromium. Uso: node tests/humo.js [carpeta-de-capturas] */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const R = path.join(__dirname, '..'), cap = process.argv[2], TIPO = {'.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webmanifest': 'application/manifest+json'};
const srv = http.createServer((q, r) => { const f = path.join(R, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!f.startsWith(R) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': TIPO[path.extname(f)] || 'text/plain'}); fs.createReadStream(f).pipe(r); });
(async () => {
  await new Promise(k => srv.listen(0, k)); const url = `http://localhost:${srv.address().port}/`, b = await chromium.launch();
  const errores = [];
  const nueva = async o => { const c = await b.newContext(o), p = await c.newPage(); p.on('pageerror', e => errores.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/fonts\.g|ERR_|Failed to load/.test(m.text())) errores.push(m.text()); }); p.on('dialog', d => d.accept()); await p.route(/fonts\.(googleapis|gstatic)/, r => r.abort()); await p.goto(url); return p; };
  const p = await nueva({viewport: {width: 1280, height: 900}, deviceScaleFactor: 2}), foto = async (q, n) => { if (cap) await q.screenshot({path: path.join(cap, n + '.png')}); };
  const nav = t => p.click(`#nav button:text-is("${t}")`);
  await foto(p, '1-inicio');
  // selección: Estado, Generalitat, Crevillent y un municipio con temario orientativo
  await p.check('[data-op=age]'); await p.check('[data-op=gva]');
  await p.fill('#busca', 'crevi'); await p.check('#muns [data-op]'); await p.fill('#busca', 'elx'); assert.equal(await p.locator('#muns .oa-op').count(), 1, 'encuentra Elche por su nombre valenciano');
  await p.check('#muns [data-op]'); await p.uncheck('#soloConv'); await p.fill('#busca', ''); assert.equal(await p.locator('#muns .oa-op').count(), 542);
  await p.selectOption('#prov', '12'); assert.equal(await p.locator('#muns .oa-op').count(), 135, 'filtra por provincia'); await p.selectOption('#prov', '');
  assert.match(await p.textContent('#pie'), /4 oposiciones/);
  await nav('Plan'); assert.match(await p.textContent('h1 + p'), /entran en tus 4 oposiciones/); await foto(p, '2-plan');
  await p.click('.oa-tema [data-tema=lpac-actos]'); await p.waitForSelector('#ley details'); await p.click('#ley summary >> nth=0'); await foto(p, '3-tema');
  // práctica
  await p.click('[data-prac=lpac-actos]'); await p.selectOption('#pFuente', 'ley'); await p.click('#empPrac');
  await foto(p, '4-pregunta'); await p.click('.oa-o >> nth=0'); await p.waitForSelector('.oa-exp blockquote'); await foto(p, '5-solucion');
  assert.equal(await p.locator('.oa-o.ok').count(), 1);
  await p.reload(); await nav('Practicar'); assert.equal(await p.locator('.oa-exp').count(), 1, 'la sesión sobrevive a recargar');
  await p.click('#salir');
  // cada temario oficial está asignado a su oposición
  assert.deepEqual(await p.evaluate(() => Object.keys(D.temarios).filter(k => !OPS.some(o => o.tem === k))), [], 'temarios sin oposición');
  // universidades: apartado propio, sus convocatorias del BOE y la segunda parte del examen sobre todo el temario
  assert.deepEqual(await p.evaluate(() => OPS.filter(o => o.nivel === 'Universitaria').map(o => [o.nombre, o.prov, o.conv.length > 0])), [['Universidad Miguel Hernández de Elche', '03', true], ['Universitat de València', '46', true]]);
  assert(await p.evaluate(() => { const x = D.temarios['universidad miguel hernandez de elche']; return Math.abs(Object.values(PESOS['universidad miguel hernandez de elche']).reduce((a, b) => a + b, 0) - 1) < 1e-9 && PESOS['universidad miguel hernandez de elche'].eacv > 0 && x.temas.length === 27; }), 'pesos de la UMH');
  // las normas propias de las universidades enlazan a su documento, y cada tema suyo tiene preguntas
  assert.deepEqual(await p.evaluate(() => D.temas.filter(t => /^(umh|uv)-/.test(t.id) && D.preguntas.filter(q => q.temas.includes(t.id)).length < 5).map(t => t.id)), [], 'temas de universidad sin preguntas');
  assert.deepEqual(await p.evaluate(() => ['EUMH', 'BUMH', 'EUV', 'RUV', 'D101'].map(l => urlLey(l, '1')).filter(u => !/^https:\/\/[^/]*(umh|uv|gva)\.es\//.test(u))), [], 'enlaces de las normas de universidad');
  // con el banco completo, todos los simulacros salen con su número de preguntas
  assert.deepEqual(await p.evaluate(() => Object.entries(D.temarios).map(([k, x]) => [k, x.examen.bloques.reduce((a, b) => a + b.n, 0), montaExamen(x, PESOS[k], D.preguntas, x.examen.bloques.reduce((a, b) => a + b.n, 0), 's').length]).filter(([, a, b]) => a !== b)), [], 'simulacros incompletos');
  // simulacros: tamaño exacto y respuestas aciertas/falladas
  await p.evaluate(() => { S.ops.push('m03104', 'm03133', 'odiputacion-provincial-de-alicante', 'm03066'); });
  await nav('Simulacro'); const esperado = {age: 110, gva: 95, m03059: 50, m03104: 40, m03133: 50, 'odiputacion-provincial-de-alicante': 60, m03066: 50};
  for (const [id, n] of Object.entries(esperado)) {
    await nav('Simulacro'); if (await p.locator('#otro').count()) await p.click('#otro');
    await p.click(`[data-sim=${id}] >> nth=0`); const k = await p.locator('.oa-mapa button').count(); console.log('simulacro', id, k, 'de', n); assert.equal(k, n);
    if (id !== 'age') { await p.click('#salir'); continue; }
    await p.waitForFunction(() => /^(1:)?\d+:\d\d/.test(document.getElementById('reloj').textContent)); await foto(p, '6-simulacro');
    for (let i = 0; i < 6; i++) { await p.click(`.oa-o >> nth=${i % 4}`); await p.click('[data-paso="1"]'); }
    await p.click('#salir'); await p.waitForSelector('.oa-cifras'); await foto(p, '7-resultado');
    assert.match((await p.textContent('.oa-cifras')).replace(/\s+/g, ''), /104enblanco/);
    await p.click('#revisar'); await p.waitForSelector('.oa-exp'); await p.click('#volverRes');
  }
  // IA simulada: una pregunta válida, una con cita inventada y una que falla la comprobación a ciegas
  const ley = JSON.parse(fs.readFileSync(path.join(R, 'data/textos/ce-corona.json')))[0].arts;
  let fase = 0, enviado = '';
  await p.route('https://api.openai.com/**', async r => {
    const cuerpo = r.request().postData(); enviado += cuerpo; const pr = JSON.parse(cuerpo).messages.at(-1).content; let j;
    if (!fase++) { const n = pr.match(/\[CE:(\d+)\]/)[1], a = ley.find(x => x.n === n), g = (e, c, z) => ({enunciado: e, opciones: ['buena' + z, 'mala uno' + z, 'mala dos' + z, 'mala tres' + z], correcta: 1, ley: 'CE', art: n, cita: c}), ci = a.p.join(' ').slice(0, 60);
      j = {preguntas: [g('Primera pregunta de prueba sobre sucesión', ci, 'A'), g('Segunda totalmente distinta inventada', 'esta frase no figura en ninguna ley española', 'B'), g('Tercera cuestión dudosa acerca del refrendo', ci, 'C')]}; }
    else { const pos = z => +pr.match(new RegExp(`(\\d)\\) buena${z}`))[1]; j = {respuestas: [pos('A'), pos('C') % 4 + 1]}; }
    r.fulfill({json: {choices: [{message: {content: JSON.stringify(j)}, finish_reason: 'stop'}]}, headers: {'access-control-allow-origin': '*'}});
  });
  await nav('Preguntas con IA'); await p.selectOption('#iaProv', 'openai'); await p.fill('#iaKey', 'clave-de-prueba'); await p.click('#iaGuarda'); await p.selectOption('#iaTema', 'ce-corona'); await p.click('#iaGen');
  await p.waitForFunction(() => /Aceptadas|Error|error/.test(document.getElementById('iaOut').textContent)); const ia = await p.textContent('#iaOut'); console.log(ia); assert.match(ia, /Aceptadas: 1. Descartadas: 2/); await foto(p, '8-ia');
  // copia de seguridad: sin la clave
  await nav('Mis datos'); const [d] = await Promise.all([p.waitForEvent('download'), p.click('#expo')]); const f = await d.path(), txt = fs.readFileSync(f, 'utf8'); assert(!txt.includes('clave-de-prueba'), 'la copia no lleva la clave');
  await p.click('#borra'); assert.match(await p.textContent('main'), /respondidas: 0/); await p.setInputFiles('#impo', {name: 'c.json', mimeType: 'application/json', buffer: Buffer.from(txt)}); await p.waitForFunction(() => !/respondidas: 0/.test(document.querySelector('main').textContent) && /generadas: 1/.test(document.querySelector('main').textContent));
  // móvil: ninguna pantalla se desborda
  const m = await nueva({viewport: {width: 375, height: 760}, deviceScaleFactor: 2}); await m.check('[data-op=age]'); await m.check('[data-op=gva]');
  for (const v of ['inicio', 'plan', 'temario', 'practica', 'simulacro', 'ia', 'datos']) { await m.click(`#nav [data-ir=${v}]`); const w = await m.evaluate(() => document.documentElement.scrollWidth); await foto(m, 'm-' + v); assert(w <= 375, `${v} se desborda en móvil: ${w}px`); }
  assert.deepEqual(errores, []); console.log('Humo: correcto'); await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
