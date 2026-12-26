/* ══ Lógica pura, sin DOM (se prueba en Node con tests/test_nucleo.js). Azar, reparto, predicción y repaso: de OráculoOposiciones ══ */
function semillaDe(s) { let h = 1779033703 ^ String(s).length; for (let i = 0; i < String(s).length; i++) { h = Math.imul(h ^ String(s).charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; } return h >>> 0; }
function rng(seed) { let a = typeof seed === 'number' ? seed >>> 0 : semillaDe(seed); return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function baraja(arr, r) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

const sinTema = id => /-otros$/.test(String(id));
/* {año: {tema: n}} de un bloque, sin preguntas de reserva ni sin tema (las de reserva no siempre se corrigen) */
function conteosBloque(preguntas, bloque) {
  const c = {};
  for (const q of preguntas) {
    if (q.bloque !== bloque || q.reserva || sinTema(q.tema) || !q.anio) continue;
    (c[q.anio] = c[q.anio] || {}); c[q.anio][q.tema] = (c[q.anio][q.tema] || 0) + 1;
  }
  return c;
}
const aniosDe = c => Object.keys(c).map(Number).sort((a, b) => a - b);
function cuotas(c) {
  const o = {};
  for (const y of aniosDe(c)) { const tot = Object.values(c[y]).reduce((s, v) => s + v, 0) || 1; o[y] = {}; for (const k in c[y]) o[y][k] = c[y][k] / tot; }
  return o;
}

/* Predicción para el examen «obj» con los anteriores (dentro de un bloque de n preguntas):
   media ponderada con semivida «h» exámenes-año (lo reciente pesa más) + tendencia lineal ponderada amortiguada a la mitad.
   Se renormaliza para que la suma sea n. El intervalo combina la dispersión histórica y el azar de un recuento (Poisson). */
function predice(c, obj, {h = 3, amort = 0.5, n = 30, asigs} = {}) {
  const q = cuotas(c), ys = aniosDe(c).filter(y => y < obj);
  if (!ys.length) return {filas: [], anios: []};
  const ids = asigs || [...new Set(ys.flatMap(y => Object.keys(q[y])))];
  const w = ys.map(y => Math.pow(0.5, (obj - 1 - y) / h)), W = w.reduce((s, v) => s + v, 0);
  const yb = ys.reduce((s, y, i) => s + w[i] * y, 0) / W;
  const filas = ids.map(id => {
    const s = ys.map(y => q[y][id] || 0);
    const m = s.reduce((a, v, i) => a + w[i] * v, 0) / W;
    let sxx = 0, sxy = 0; ys.forEach((y, i) => { sxx += w[i] * (y - yb) ** 2; sxy += w[i] * (y - yb) * (s[i] - m); });
    const b = sxx > 0 && ys.length >= 3 ? sxy / sxx : 0;
    const p = Math.max(0, m + amort * b * (obj - yb));
    const res = ys.map((y, i) => s[i] - (m + b * (y - yb)));
    const sd = Math.sqrt(res.reduce((a, r, i) => a + w[i] * r * r, 0) / W);
    const ult = ys.slice(-3).map(y => ({anio: y, n: (c[y] || {})[id] || 0}));
    const ultimaVez = [...ys].reverse().find(y => ((c[y] || {})[id] || 0) > 0) || null;
    const veces = ys.filter(y => ((c[y] || {})[id] || 0) > 0).length;
    return {id, cuota: p, tendencia: b, sd, ult, ultimaVez, veces};
  });
  const tot = filas.reduce((a, f) => a + f.cuota, 0) || 1;
  for (const f of filas) {
    f.cuota /= tot; f.n = f.cuota * n;
    const sdN = Math.sqrt((f.sd * n) ** 2 + f.n);
    f.lo = Math.max(0, Math.round(f.n - 1.28 * sdN)); f.hi = Math.round(f.n + 1.28 * sdN);   // ≈ intervalo del 80 %
    f.prob = 1 - Math.exp(-f.n);                                                              // P(al menos una pregunta) con Poisson
    f.tend = f.tendencia * n > 0.4 ? 'sube' : f.tendencia * n < -0.4 ? 'baja' : 'estable';
  }
  filas.sort((a, b) => b.n - a.n);
  return {filas, anios: ys};
}

/* reparto entero de n preguntas según las cuotas (restos mayores) */
function reparto(filas, n) {
  const base = filas.map(f => ({id: f.id, x: f.cuota * n})); base.forEach(b => { b.k = Math.floor(b.x); b.r = b.x - b.k; });
  let falta = n - base.reduce((a, b) => a + b.k, 0);
  [...base].sort((a, b) => b.r - a.r).forEach(b => { if (falta > 0) { b.k++; falta--; } });
  return Object.fromEntries(base.map(b => [b.id, b.k]));
}
const utilizable = q => q && q.correcta && !q.anulada && !q.imagen && Array.isArray(q.opciones) && q.opciones.length === 4;

function fechaMadrid(d = new Date()) { return new Intl.DateTimeFormat('en-CA', {timeZone: 'Europe/Madrid'}).format(d); }
const palabras = s => new Set(String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').match(/[a-zñ0-9]{4,}/g) || []);
function jaccard(a, b) { const A = palabras(a), B = palabras(b); if (!A.size || !B.size) return 0; let i = 0; A.forEach(x => { if (B.has(x)) i++; }); return i / (A.size + B.size - i); }
const INTERVALOS = [1, 3, 7, 21, 60];
const sumaDias = (f, d) => new Date(Date.parse(f + 'T12:00:00Z') + d * 864e5).toISOString().slice(0, 10);
function registra(h, acierto, hoy) {
  const e = {v: 0, ok: 0, ko: 0, caja: null, prox: null, ...(h || {})}; e.v++; e.ult = hoy;
  if (acierto) {
    e.ok++;
    if (e.caja !== null) { e.caja = Math.min(5, e.caja + 1); e.prox = e.caja >= 5 ? null : sumaDias(hoy, INTERVALOS[e.caja - 1]); }
  } else { e.ko++; e.caja = 0; e.prox = sumaDias(hoy, INTERVALOS[0]); }
  return e;
}
const pendientes = (hist, hoy) => Object.entries(hist || {}).filter(([, e]) => e.prox && e.prox <= hoy).sort((a, b) => a[1].prox.localeCompare(b[1].prox) || a[1].caja - b[1].caja).map(([id]) => id);

/* ── propio de OráculoAuxiliar ── */
const llano = s => String(s || '').replace(/\s+/g, ' ').trim().toLowerCase();

/* Peso de cada tema común en un temario (suma 1). Dentro de cada bloque se usa «esperadas» ({idTemaOficial: n}, de la predicción)
   o, si no hay exámenes detrás, un reparto a partes iguales. */
function pesos(temario, esperadas) {
  const bl = temario.examen.bloques.map((b, i) => ({n: b.n, ts: temario.temas.filter(x => (b.todo || x.bloque === i) && x.comunes.length)}));   // sin materias que la app no cubre
  const fuera = bl.some((_, i) => temario.examen.bloques[i].todo) ? [] : temario.temas.filter(x => x.bloque == null && x.comunes.length), en = bl.reduce((a, b) => a + b.ts.length, 0);
  bl.push({n: bl.reduce((a, b) => a + b.n, 0) * fuera.length / en, ts: fuera});   // temas de otros ejercicios: pesan como la media de los del test
  const out = {}, tot = bl.reduce((a, b) => a + b.n, 0);
  for (const {n: nb, ts} of bl) for (const x of ts) {
    const n = esperadas ? esperadas[x.id] || 0 : nb / ts.length;
    for (const c of x.comunes) out[c] = (out[c] || 0) + n / x.comunes.length / tot;
  }
  return out;
}

/* Temas de la selección ordenados por lo que rinden: media del peso en las oposiciones elegidas.
   ops: [{id, pesos}]; dominio: {tema: 0..1}, lo ya sabido, que resta prioridad. */
function planSeleccion(ops, dominio = {}) {
  const t = {};
  for (const o of ops) for (const [id, p] of Object.entries(o.pesos)) { const e = t[id] = t[id] || {id, peso: 0, en: []}; e.peso += p / ops.length; e.en.push(o.id); }
  return Object.values(t).map(e => ({...e, prioridad: e.peso * (1 - 0.8 * (dominio[e.id] || 0))})).sort((a, b) => b.prioridad - a.prioridad);
}

/* Examen con la estructura de un temario. banco: [{id, temas, origen}]. Primero se reparte por temas y luego se completa el bloque. */
function montaExamen(temario, pesosTemario, banco, n, semilla, prefiere = () => false) {
  const r = rng(semilla), usados = new Set(), sel = [], tot = temario.examen.bloques.reduce((a, b) => a + b.n, 0);
  const npb = reparto(temario.examen.bloques.map((b, i) => ({id: i, cuota: b.n / tot})), n);
  temario.examen.bloques.forEach((b, i) => {
    const ids = [...new Set(temario.temas.filter(x => b.todo || x.bloque === i).flatMap(x => x.comunes))];
    const orden = baraja(banco.filter(q => q.temas.some(x => ids.includes(x))), r).sort((x, y) => prefiere(y, i) - prefiere(x, i));
    const w = ids.reduce((a, x) => a + (pesosTemario[x] || 0), 0) || 1, rep = reparto(ids.map(x => ({id: x, cuota: (pesosTemario[x] || 0) / w})), npb[i]), bl = [];
    const toma = q => { usados.add(q.id); bl.push(q); };
    for (const id of ids) orden.filter(q => !usados.has(q.id) && q.temas.includes(id)).slice(0, rep[id]).forEach(toma);
    orden.filter(q => !usados.has(q.id)).slice(0, npb[i] - bl.length).forEach(toma);
    sel.push(...baraja(bl, r).map(q => ({...q, bloque: i})));
  });
  return sel;
}

/* Las preguntas propias llevan la correcta en primer lugar: hay que barajar. Las oficiales conservan su orden («a y b son correctas»). */
function ordenOpciones(q, r) { return q.origen.tipo === 'age' ? [0, 1, 2, 3] : baraja([0, 1, 2, 3], r); }

function puntua(qs, resp, penal) {
  let ac = 0, fa = 0; qs.forEach((q, i) => { if (resp[i] == null) return; resp[i] === q.correcta - 1 ? ac++ : fa++; });
  const neta = Math.max(0, ac - fa * penal);
  return {ac, fa, bl: qs.length - ac - fa, neta: Math.round(neta * 100) / 100, sobre10: qs.length ? Math.round(neta / qs.length * 100) / 10 : 0};
}

/* Filtro de una pregunta generada por IA: devuelve el motivo de rechazo o null. arts: {«LEY:n»: texto} enviado a la IA */
function rechaza(g, arts, banco) {
  if (!g || !g.enunciado || !Array.isArray(g.opciones) || g.opciones.length !== 4) return 'formato incompleto';
  if (new Set(g.opciones.map(llano)).size !== 4) return 'opciones repetidas';
  if (!(g.correcta >= 1 && g.correcta <= 4)) return 'sin respuesta correcta válida';
  if (arts) {
    const tx = arts[`${g.ley}:${g.art}`];
    if (!tx) return 'cita un artículo que no se le dio';
    if (llano(g.cita).length < 20 || !llano(tx).includes(llano(g.cita))) return 'la cita no aparece literalmente en la ley';
  }
  if (banco.some(q => jaccard(q.enunciado, g.enunciado) > 0.75)) return 'demasiado parecida a otra del banco';
  return null;
}

if (typeof module !== 'undefined') module.exports = {rng, baraja, reparto, predice, conteosBloque, aniosDe, registra, pendientes, jaccard, pesos, planSeleccion, montaExamen, ordenOpciones, puntua, rechaza};
