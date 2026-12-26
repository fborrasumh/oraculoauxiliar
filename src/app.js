/* ══ OráculoAuxiliar · interfaz ══ */
const REPO = 'fborrasumh/oraculoauxiliar';
const VACIO = {ops: [], hist: {}, gen: [], ses: null, examenes: []};
let S = structuredClone(VACIO), vista = 'inicio', arg = null, reloj = null;
const NAV = [['inicio', 'Mis oposiciones'], ['plan', 'Plan'], ['temario', 'Temario'], ['practica', 'Practicar'], ['simulacro', 'Simulacro'], ['ia', 'Preguntas con IA'], ['datos', 'Mis datos']];
const TEMA = Object.fromEntries(D.temas.map(x => [x.id, x]));
const pc = x => (x * 100).toLocaleString('es-ES', {maximumFractionDigits: 1}) + ' %';
const cuantas = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`;
const fecha = f => new Date(f + 'T12:00:00').toLocaleDateString('es-ES', {day: 'numeric', month: 'long', year: 'numeric'});
const restan = p => p ? `cada fallo resta ${p === .25 ? 'un cuarto de' : p === .5 ? 'medio' : p > .3 && p < .34 ? 'un tercio de' : p.toLocaleString('es-ES')} acierto` : 'los fallos no restan';
const fechaLey = f => fecha(`${f.slice(0, 4)}-${f.slice(4, 6)}-${f.slice(6, 8)}`);
const urlLey = (ley, b) => D.leyes[ley].url || `https://www.boe.es/buscar/act.php?id=${D.leyes[ley].boe}${b ? '#' + b : ''}`;

/* ── catálogo de oposiciones ── */
const UNIS = {umh: 'Universidad Miguel Hernández de Elche', ua: 'Universidad de Alicante', uv: 'Universitat de València', upv: 'Universitat Politècnica de València', uji: 'Universitat Jaume I'};
const convUni = u => D.conv.anuncios.filter(a => a.uni === u);
const PROVS = {'03': 'Alicante', '12': 'Castellón', '46': 'Valencia'};
const BOPS = {   // boletín de cada provincia; solo el de Alicante tiene un enlace fijo por número
  '03': b => `https://www.dip-alicante.es/bop2/pdftotal/${b.fecha.replace(/-/g, '/')}_${b.num}/bop.pdf`, '12': () => 'https://bop.dipcas.es/', '46': () => 'https://bop.dival.es/bop/'};
const OPS = (() => {
  const o = [{id: 'age', nombre: 'Administración del Estado', nivel: 'Estatal', tem: 'age', conv: []}, {id: 'gva', nombre: 'Generalitat Valenciana', nivel: 'Autonómica', tem: 'gva', conv: []}];
  for (const m of D.municipios) o.push({id: 'm' + m.id, nombre: m.nombre, nivel: 'Municipal', prov: m.id.slice(0, 2), tem: D.temarios[norm(m.nombre)] ? norm(m.nombre) : 'local', conv: D.conv.anuncios.filter(a => a.mun === m.id)});
  const otros = {};
  for (const a of D.conv.anuncios.filter(x => !x.mun && !x.uni)) { const n = a.organismo.replace('Diputacion', 'Diputación').replace('/Alacant', ''); (otros[n] = otros[n] || []).push(a); }
  for (const n in otros) o.push({id: 'o' + norm(n).replace(/ /g, '-'), nombre: n, nivel: 'Provincial', prov: otros[n][0].prov || '03', tem: D.temarios[norm(n)] ? norm(n) : 'local', conv: otros[n]});
  for (const [k, x] of Object.entries(D.temarios)) if (x.entidad) o.push({id: 'o' + k.replace(/ /g, '-'), nombre: x.entidad, nivel: x.uni ? 'Universitaria' : 'Provincial', prov: x.prov, tem: k, conv: x.uni ? convUni(x.uni) : []});
  return o;
})();
const OP = Object.fromEntries(OPS.map(o => [o.id, o]));
/* predicción del reparto por tema del examen del Estado, con los exámenes de 2022 a 2026 */
const PRED = (() => { const e = {}; [['b1', 30], ['psico', 30], ['b2', 50]].forEach(([b, n]) => { const c = conteosBloque(D.recuentosAge, b); predice(c, aniosDe(c).at(-1) + 1, {n}).filas.forEach(f => { e[f.id] = f.n; }); }); return e; })();
const PESOS = Object.fromEntries(Object.entries(D.temarios).map(([k, x]) => [k, pesos(x, k === 'age' ? PRED : null)]));
const sel = () => S.ops.map(id => OP[id]).filter(Boolean);
const banco = () => [...D.preguntas, ...S.gen];
const porId = id => banco().find(q => q.id === id);
function dominio() {   // por tema: aciertos/respuestas, solo con 5 respuestas o más
  const a = {}; for (const [id, h] of Object.entries(S.hist)) { const q = porId(id); if (q) for (const x of q.temas) { const e = a[x] = a[x] || {v: 0, ok: 0}; e.v += h.v; e.ok += h.ok; } }
  return a;
}
const planActual = () => { const d = dominio(); return planSeleccion(sel().map(o => ({id: o.id, pesos: PESOS[o.tem]})), Object.fromEntries(Object.entries(d).filter(([, e]) => e.v >= 5).map(([k, e]) => [k, e.ok / e.v]))); };
const etiqueta = o => D.temarios[o.tem].oficial ? '<span class="oa-tag of">Temario oficial</span>' + (D.temarios[o.tem].interna ? ' <span class="oa-tag or">Solo promoción interna</span>' : '') : '<span class="oa-tag or">Temario orientativo, no oficial</span>';

/* ── navegación ── */
function ir(v, a = null) { clearInterval(reloj); vista = v; arg = a; pinta(); scrollTo(0, 0); }
function pinta() {
  $('nav').innerHTML = NAV.map(([k, n]) => `<button type="button" data-ir="${k}"${k === vista ? ' aria-current="page"' : ''}>${n}</button>`).join('');
  $('app').innerHTML = VISTAS[vista]();
  (TRAS[vista] || (() => {}))();
}
const sinSel = () => `<h1>Elige primero tus oposiciones</h1><p class="oa-lede">El plan, el temario y los simulacros se adaptan a las que marques.</p><button class="btn btn-primary" type="button" data-ir="inicio">Elegir oposiciones</button>`;

function tarjetaOp(o) {
  const c = o.conv[0], ts = D.temarios[o.tem].temas, n = ts.filter(x => !x.num.startsWith('Ps.')).length;
  return `<label class="oa-op"><input type="checkbox" data-op="${o.id}"${S.ops.includes(o.id) ? ' checked' : ''}><span><b>${esc(o.nombre)}</b>${etiqueta(o)}
  <small>${o.prov ? PROVS[o.prov] + ' · ' : ''}${n} temas${n < ts.length ? ' y psicotécnicos' : ''}${c ? ` · Última convocatoria en el BOE: ${fecha(c.fecha)}` : o.nivel === 'Municipal' ? ' · Sin convocatoria localizada desde 2024' : ''}</small></span></label>`;
}
function listaMun() {
  const q = norm($('busca')?.value || ''), solo = $('soloConv') ? $('soloConv').checked : true, pr = $('prov')?.value || '';
  const l = OPS.filter(o => o.nivel === 'Municipal' && (!pr || o.prov === pr) && (q ? norm(o.nombre).includes(q) : !solo || o.conv.length)).sort((a, b) => a.nombre.localeCompare(b.nombre, 'es'));
  return l.length ? l.map(tarjetaOp).join('') : '<p class="oa-mini">Ningún municipio coincide con esa búsqueda.</p>';
}
const pieInicio = () => S.ops.length ? `<b>${S.ops.length === 1 ? '1 oposición elegida' : S.ops.length + ' oposiciones elegidas'}</b><button class="btn btn-primary" type="button" data-ir="plan">Ver mi plan</button>` : '<span class="oa-mini">Marca al menos una oposición para ver tu plan.</span>';

const otrasUnis = () => {   // las que no tienen temario: última convocatoria del BOE, si la hay
  const l = Object.keys(UNIS).filter(u => !Object.values(D.temarios).some(x => x.uni === u)), con = l.filter(u => convUni(u).length), sin = l.filter(u => !convUni(u).length).map(u => UNIS[u]);
  return `<p class="oa-mini" style="margin-top:12px;max-width:80ch">Sin temario en la app: ${con.map(u => { const c = convUni(u)[0]; return `${esc(UNIS[u])} (<a href="https://www.boe.es/diario_boe/txt.php?id=${c.boe}" target="_blank" rel="noopener">última convocatoria, ${fecha(c.fecha)}</a>${/Sistema selectivo: Concurso\./i.test(c.detalle[0]) ? ', por concurso de méritos, sin examen' : ''})`; }).concat(sin.length ? `${sin.join(' y ')} (ninguna plaza de auxiliar administrativo en el BOE desde ${fecha(D.conv.desde)})` : []).join('; ')}.</p>`;
};

const VISTAS = {
  inicio: () => `<h1>Prepara varias oposiciones de auxiliar administrativo a la vez</h1>
    <p class="oa-lede">Marca las que te interesan. Los temarios se parecen mucho: aquí estudias cada tema una vez y ves para cuáles te sirve. ¿Vas en coche? <a href="podcast.html">Escucha los temas en el pódcast</a>.</p>
    <h2>Estado y Generalitat</h2><div class="oa-ops">${OPS.filter(o => o.tem === 'age' || o.tem === 'gva').map(tarjetaOp).join('')}</div>
    <h2>Universidades públicas</h2><div class="oa-ops">${OPS.filter(o => o.nivel === 'Universitaria').map(tarjetaOp).join('')}</div>${otrasUnis()}
    <h2>Municipios de Alicante, Castellón y Valencia</h2>
    <div class="oa-fila" style="margin-bottom:14px"><input class="oa-in" id="busca" type="search" placeholder="Busca entre los ${D.municipios.length} municipios" aria-label="Buscar municipio"><select class="oa-sel" id="prov" aria-label="Provincia"><option value="">Las tres provincias</option>${Object.entries(PROVS).map(([k, n]) => `<option value="${k}">${n}</option>`).join('')}</select><label class="oa-fila"><input type="checkbox" id="soloConv" checked> Solo con convocatoria desde 2024</label></div>
    <div class="oa-ops" id="muns"></div>
    <h2>Diputaciones y otras entidades</h2><div class="oa-ops">${OPS.filter(o => o.nivel === 'Provincial').map(tarjetaOp).join('')}</div>
    <div class="oa-pie" id="pie">${pieInicio()}</div>`,

  plan: () => {
    if (!sel().length) return sinSel();
    const p = planActual(), d = dominio(), mx = p[0].peso, hoy = fechaMadrid(), pend = pendientes(S.hist, hoy).filter(porId).length, comunes = p.filter(x => x.en.length === sel().length);
    const cub = comunes.reduce((a, x) => a + x.peso, 0);
    return `<h1>Tu plan de estudio</h1>
    <p class="oa-lede">${sel().length > 1 ? `Hay ${comunes.length} temas que entran en tus ${sel().length} oposiciones y suman de media el ${pc(cub)} del examen. ` : ''}El orden tiene en cuenta cuánto pesa cada tema y, cuando llevas 5 respuestas o más, cuánto dominas.</p>
    ${pend ? `<div class="card oa-fila"><b>Tienes ${pend} ${pend === 1 ? 'pregunta' : 'preguntas'} para repasar hoy</b><button class="btn btn-ok btn-sm" type="button" data-repaso="1">Repasar ahora</button></div>` : ''}
    <div class="card">${p.map(x => { const e = d[x.id]; return `<div class="oa-tema"><div><b>${esc(TEMA[x.id].nombre)}</b><span class="oa-mini">${sel().length > 1 ? (x.en.length === sel().length ? 'Entra en todas' : 'Entra en ' + x.en.map(i => esc(OP[i].nombre)).join(', ')) + ' · ' : ''}${e ? `${e.ok} de ${e.v} aciertos` : 'Sin practicar'}</span></div>
      <div class="oa-peso"><div class="oa-barra"><i style="width:${x.peso / mx * 100}%"></i></div><span class="oa-mini">${pc(x.peso)} del examen</span></div>
      <button class="btn btn-ghost btn-sm" type="button" data-tema="${x.id}">Estudiar</button></div>`; }).join('')}</div>
    <h2>De dónde sale el peso de cada tema</h2><p class="oa-mini" style="max-width:75ch">En el Estado es una predicción a partir de los exámenes oficiales de 2022 a 2026. En el resto no hay exámenes publicados suficientes: las preguntas de cada bloque se reparten a partes iguales entre sus temas. Es una orientación, no un pronóstico.</p>
    <h2>Convocatorias de tus oposiciones</h2>${sel().map(ficha).join('')}`;
  },

  temario: () => {
    if (arg) return vistaTema(TEMA[arg]);
    if (!sel().length) return sinSel();
    return `<h1>Temario</h1><p class="oa-lede">El programa de cada oposición y los temas en los que se estudia aquí.</p>${sel().map((o, i) => { const x = D.temarios[o.tem]; return `<details class="card"${i ? '' : ' open'}><summary><b>${esc(o.nombre)}</b> ${etiqueta(o)}</summary>
      <p class="oa-mini">Fuente: ${x.fuente.url ? `<a href="${x.fuente.url}" target="_blank" rel="noopener">${esc(x.fuente.txt)}</a>` : esc(x.fuente.txt)}</p>
      ${x.temas.map(z => `<div class="oa-tema" style="grid-template-columns:minmax(0,1fr)"><div><b>${esc(z.num)}. ${esc(z.texto)}</b>${z.falta ? `<p class="oa-mini"><span class="oa-tag or">Estudia aparte: ${esc(z.falta)}</span> ${o.nivel === 'Universitaria' ? 'La app no lo cubre: búscalo' : z.comunes.length ? 'No está en el texto consolidado del BOE; búscala' : 'Prepáralo con la documentación que encuentres'} en la web o el boletín de quien convoca.</p>` : ''}<p class="oa-mini">${z.comunes.map(c => `<button class="oa-link" type="button" data-tema="${c}">${esc(TEMA[c].nombre)}</button>`).join(' · ')}</p></div></div>`).join('')}</details>`; }).join('')}`;
  },

  practica: () => {
    if (S.ses && S.ses.modo !== 'examen') return vistaPregunta();
    const ts = sel().length ? planActual().map(x => TEMA[x.id]) : D.temas, pend = pendientes(S.hist, fechaMadrid()).filter(porId).length;
    return `<h1>Practicar</h1><p class="oa-lede">Respondes y ves al momento la solución con su artículo. Lo que falles volverá a los 1, 3, 7, 21 y 60 días.</p>
    <div class="card"><div class="oa-fila"><select class="oa-sel" id="pTema" aria-label="Tema"><option value="">${sel().length ? 'Todos los temas de mis oposiciones' : 'Todos los temas'}</option>${ts.map(x => { const n = D.preguntas.filter(q => q.temas.includes(x.id)).length + S.gen.filter(q => q.temas.includes(x.id)).length; return `<option value="${x.id}"${arg === x.id ? ' selected' : ''}${n ? '' : ' disabled'}>${esc(x.nombre)} (${n})</option>`; }).join('')}</select>
    <select class="oa-sel" id="pFuente" aria-label="Tipo de pregunta"><option value="">Todas las preguntas</option><option value="age">Solo de exámenes oficiales del Estado</option><option value="ley">Solo contrastadas con la ley</option><option value="ia">Solo mis generadas con IA</option></select>
    <select class="oa-sel" id="pN" aria-label="Número de preguntas"><option>10</option><option>20</option><option>40</option></select>
    <button class="btn btn-primary" type="button" id="empPrac">Empezar</button></div></div>
    <div class="card oa-fila"><b>Repaso de fallos</b><span>${pend ? `${pend} para hoy` : 'Nada pendiente hoy'}</span><button class="btn btn-ok btn-sm" type="button" data-repaso="1"${pend ? '' : ' disabled'}>Repasar</button></div>`;
  },

  simulacro: () => {
    if (S.ses && S.ses.modo === 'examen') return S.ses.fin ? vistaResultado() : vistaPregunta();
    if (!sel().length) return sinSel();
    return `<h1>Simulacro</h1><p class="oa-lede">Con el número de preguntas, el tiempo y la penalización de cada convocatoria.</p>${sel().map(o => { const e = D.temarios[o.tem].examen, n = e.bloques.reduce((a, b) => a + b.n, 0); return `<div class="card"><h3>${esc(o.nombre)}</h3><p class="oa-mini">${etiqueta(o)}</p><p>${n} preguntas, ${e.minutos} minutos, ${restan(e.penal)}.</p><p class="oa-mini">${e.bloques.length > 1 ? e.bloques.map(b => `${esc(b.nombre)}: ${b.n}`).join(' · ') + '. ' : ''}${esc(e.nota)}</p>
      <div class="oa-fila"><button class="btn btn-primary" type="button" data-sim="${o.id}" data-n="${n}">Examen completo</button><button class="btn btn-ghost" type="button" data-sim="${o.id}" data-n="${Math.round(n / 3)}">Versión corta (${Math.round(n / 3)})</button></div></div>`; }).join('')}
      ${S.examenes.length ? `<h2>Tus últimos simulacros</h2><div class="card">${S.examenes.slice(-8).reverse().map(x => `<p>${fecha(x.f)} · ${esc(OP[x.op]?.nombre || '')}: <b>${x.nota.toLocaleString('es-ES')} sobre 10</b> <span class="oa-mini">(${x.ac} aciertos, ${x.fa} fallos, ${x.n} preguntas)</span></p>`).join('')}</div>` : ''}`;
  },

  ia: () => {
    const ts = sel().length ? planActual().map(x => TEMA[x.id]) : D.temas, pv = getProv();
    return `<h1>Preguntas nuevas con IA</h1><p class="oa-lede">Opcional, con tu propia clave. La IA redacta a partir de los artículos vigentes y otra consulta las resuelve sin ver la solución. Solo se guardan las que citan la ley palabra por palabra y coinciden en la respuesta.</p>
    <div class="card"><h3>Tu clave</h3><div class="oa-fila"><select class="oa-sel" id="iaProv" aria-label="Proveedor">${Object.entries(PROV).map(([k, x]) => `<option value="${k}"${k === pv ? ' selected' : ''}>${x.n}</option>`).join('')}</select><input class="oa-in" id="iaKey" type="password" autocomplete="off" placeholder="Pega aquí tu clave de API" aria-label="Clave de API" value="${esc(getKey())}"><input class="oa-sel" id="iaMod" aria-label="Modelo" value="${esc(getMod())}"><button class="btn btn-ghost" type="button" id="iaGuarda">Guardar clave</button></div>
    <p class="oa-mini">La clave se queda en este navegador. Al proveedor solo se le envían el nombre del tema y los artículos de la ley. Cada tanda son dos consultas que paga tu cuenta: ponle un límite de gasto.</p></div>
    <div class="card"><h3>Generar</h3><div class="oa-fila"><select class="oa-sel" id="iaTema" aria-label="Tema">${ts.map(x => `<option value="${x.id}"${arg === x.id ? ' selected' : ''}>${esc(x.nombre)}${x.preceptos.length ? '' : ' (sin ley de referencia)'}</option>`).join('')}</select><button class="btn btn-primary" type="button" id="iaGen">Generar 5 preguntas</button></div><div id="iaOut" aria-live="polite"></div></div>
    ${S.gen.length ? `<div class="card oa-fila"><b>${cuantas(S.gen.length, 'pregunta guardada', 'preguntas guardadas')}</b><button class="btn btn-ghost btn-sm" type="button" id="iaPrac">Practicar con ellas</button><button class="btn btn-ghost btn-sm" type="button" id="iaBorra">Borrarlas</button></div>` : ''}
    <p class="oa-mini" style="max-width:75ch">Ninguna persona revisa estas preguntas. En los temas sin ley de referencia (ofimática, atención al público) no hay texto con el que contrastarlas: desconfía más de ellas.</p>`;
  },

  datos: () => `<h1>Mis datos</h1><p class="oa-lede">Tu progreso vive solo en este navegador. Si borras sus datos o cambias de dispositivo, se pierde, salvo que guardes una copia.</p>
    <div class="card oa-fila"><button class="btn btn-primary" type="button" id="expo">Descargar copia</button><label class="btn btn-ghost">Recuperar una copia<input type="file" id="impo" accept="application/json" hidden></label><button class="btn btn-ghost" type="button" id="borra">Borrar todo mi progreso</button></div>
    <p class="oa-mini">Preguntas distintas respondidas: ${Object.keys(S.hist).length}. Simulacros: ${S.examenes.length}. Preguntas generadas: ${S.gen.length}. La copia no incluye tu clave de IA.</p>`,

  metodo: () => `<h1>Cómo se hace y qué no garantiza</h1><div class="card" style="max-width:820px">
    <h3>Temarios</h3><p>Son oficiales los del Estado (BOE), la Generalitat (DOGV), ${OPS.filter(o => o.nivel === 'Provincial' && D.temarios[o.tem].oficial).length} entidades provinciales, ${OPS.filter(o => o.nivel === 'Universitaria').length} universidades (DOGV) y ${Object.entries(PROVS).map(([k, n]) => `${D.municipios.filter(m => m.id.startsWith(k) && D.temarios[norm(m.nombre)]).length} municipios de ${n}`).join(', ')} (sus bases, casi todas en el BOP de su provincia). El vínculo de cada uno lleva a su boletín. Si esa convocatoria ya terminó, sirve de referencia: la siguiente puede cambiar. Los demás municipios usan un temario orientativo de elaboración propia.</p>
    <h3>Convocatorias</h3><p>Se rastrean en el BOE los anuncios de Alicante, Castellón y Valencia, y los de sus cinco universidades públicas, desde el ${fecha(D.conv.desde)} hasta el ${fecha(D.conv.hasta)}. Puede faltar alguna que no se anunciara allí, como las bolsas de empleo.</p>
    <h3>Preguntas</h3><p>${D.preguntas.filter(q => q.origen.tipo === 'age').length} son de exámenes oficiales del Estado de 2022 a 2026, con la respuesta de la plantilla publicada. Una ley o un programa pueden haber cambiado desde entonces.</p>
    <p>${D.preguntas.filter(q => q.origen.tipo === 'ley').length} están redactadas con IA y contrastadas automáticamente: un programa comprueba que la frase de la ley que justifica cada respuesta sigue, literal, en el texto vigente del BOE. Último contraste: ${fecha(D.contrastado)}. Las normas propias de las universidades no están en el BOE: su texto se extrajo de los documentos oficiales, y cada tema indica qué versión usa. No las ha revisado una persona experta, y el control no detecta una pregunta mal planteada.</p>
    <h3>Predicción</h3><p>Solo el Estado tiene bastantes exámenes publicados para estimar cuántas preguntas caerán de cada tema. Nunca predice preguntas concretas.</p></div>`
};

function ficha(o) {
  return `<div class="card"><h3>${esc(o.nombre)}</h3>${o.conv.length ? o.conv.map(c => `<p><b>${fecha(c.fecha)}</b> · <a href="https://www.boe.es/diario_boe/txt.php?id=${c.boe}" target="_blank" rel="noopener">${c.boe}</a>${c.bop.length ? ` · Bases en el BOP de ${PROVS[c.prov || '03']} núm. ${c.bop.map(b => `<a href="${BOPS[c.prov || '03'](b)}" target="_blank" rel="noopener">${b.num} (${fecha(b.fecha)})</a>`).join(' y ')}` : ''}</p>${c.detalle.map(x => `<p class="oa-mini">${esc(x)}</p>`).join('')}`).join('') : D.temarios[o.tem].fuente.url ? `<p><a href="${D.temarios[o.tem].fuente.url}" target="_blank" rel="noopener">${esc(D.temarios[o.tem].fuente.txt)}</a></p>` : '<p class="oa-mini">No se ha localizado ninguna en el BOE desde 2024. Consulta el BOP de la provincia y la web municipal.</p>'}
  <p class="oa-mini">Comprueba siempre el plazo de solicitud en el anuncio: puede estar cerrado.</p></div>`;
}

/* ── tema: articulado vigente ── */
function vistaTema(x) {
  const n = banco().filter(q => q.temas.includes(x.id)).length;
  const ep = sel().flatMap(o => D.temarios[o.tem].temas.filter(z => z.comunes.includes(x.id)).map(z => `<li><b>${esc(o.nombre)}, tema ${esc(z.num)}.</b> ${esc(z.texto)}</li>`));
  return `<button class="oa-link" type="button" data-ir="${sel().length ? 'plan' : 'inicio'}">Volver al plan</button><h1>${esc(x.nombre)}</h1>
  <div class="oa-fila" style="margin-bottom:18px"><button class="btn btn-primary" type="button" data-prac="${x.id}"${n ? '' : ' disabled'}>Practicar (${n} preguntas)</button><button class="btn btn-ghost" type="button" data-ia="${x.id}">Generar con IA</button></div>
  ${ep.length ? `<details class="card"><summary><b>Qué piden tus oposiciones de este tema</b></summary><ul>${ep.join('')}</ul></details>` : ''}
  ${D.explica[x.id] ? `<div class="card"><h3>Entiende el tema</h3><p>Explicado con un caso, esquemas y trampas de examen. Empieza por aquí y deja la ley para después.</p><p><a class="btn btn-primary" href="presentaciones/${x.id}.html">Ver la presentación (${D.explica[x.id]} diapositivas)</a></p><div id="video"></div><div id="audio"></div></div>` : ''}
  ${x.ideas.length ? `<div class="card"><h3>Ideas clave</h3><ul>${x.ideas.map(i => `<li>${esc(i)}</li>`).join('')}</ul><p class="oa-mini">Resumen propio de apoyo: no sustituye a un temario completo.</p></div>` : ''}
  ${x.preceptos.length && D.explica[x.id] ? '<h2>El texto de la ley</h2>' : ''}
  ${x.preceptos.length ? '<div id="ley" class="oa-ley"><p class="oa-mini">Cargando el articulado…</p></div>' : ''}`;
}
async function cargaVideo(id) {   // el vídeo solo aparece si está publicado
  if (!D.explica[id]) return;
  try {
    const r = await fetch('videos/indice.json'), v = r.ok && (await r.json())[id], box = $('video');
    if (!v || !box || arg !== id) return;
    box.innerHTML = `<video class="oa-video" controls preload="none" aria-label="Vídeo del tema"><source src="videos/${id}.mp4" type="video/mp4"><track kind="captions" srclang="es" label="Español" src="videos/${id}.vtt" default></video><p class="oa-mini">Vídeo de ${Math.round(v.segundos / 60)} minutos con subtítulos. Voz generada con IA.</p>`;
  } catch { /* sin conexión o sin vídeos: queda la presentación */ }
}
async function cargaAudio(id) {   // igual con el pódcast
  if (!D.explica[id]) return;
  try {
    const r = await fetch('videos/podcast.json'), v = r.ok && (await r.json()).find(e => e.tema === id), box = $('audio');
    if (!v || !box || arg !== id) return;
    box.innerHTML = `<h3 style="margin-top:20px">Escúchalo</h3><p>Dos voces conversan sobre el tema: una pregunta y la otra explica. Pensado para el coche.</p><audio controls preload="none" style="width:100%;max-width:820px" aria-label="Pódcast del tema" src="videos/${id}.mp3"></audio><p class="oa-mini">${Math.round(v.segundos / 60)} minutos. Voces y guion generados con IA. <a href="videos/${id}.mp3" download>Descargar</a> · <a href="podcast.html#${id}">Todos los episodios</a></p>`;
  } catch { /* sin conexión o sin audios */ }
}
async function textos(id) { const r = await fetch(`data/textos/${id}.json`); if (!r.ok) throw new Error('No se pudo cargar el articulado.'); return r.json(); }
const rotulo = a => /^(Artículo|Article) \S+$/.test(a.titulo) && a.p[0] ? `${a.titulo.replace(/\.$/, '')}. ${a.p[0].slice(0, 80).replace(/^\d+\. /, '')}…` : a.titulo;   // artículos sin título: las primeras palabras
async function cargaLey(id) {
  const box = $('ley'); if (!box) return;
  try {
    const con = new Set(D.preguntas.filter(q => q.origen.tipo === 'ley').map(q => `${q.origen.ley}:${q.origen.art}`)), ls = await textos(id);
    if (arg !== id) return;
    box.innerHTML = ls.map(l => `<div class="card"><h3>${esc(D.leyes[l.ley].nombre)}</h3><p class="oa-mini">${D.leyes[l.ley].norma ? `Versión: ${esc(D.leyes[l.ley].version)}. Texto extraído con un programa del documento oficial: puede tener algún defecto de formato.` : `Texto vigente del BOE a ${fecha(D.contrastado)}.`} <a href="${urlLey(l.ley)}" target="_blank" rel="noopener">Ver ${D.leyes[l.ley].norma ? 'el documento oficial' : 'la norma completa'}</a></p>${l.arts.map(a => `<details><summary>${esc(rotulo(a))}${con.has(l.ley + ':' + a.n) ? ' <span class="oa-tag of">Con preguntas</span>' : ''}</summary>${a.p.map(p => `<p>${esc(p)}</p>`).join('')}${D.leyes[l.ley].norma ? '' : `<p class="oa-mini">Redacción en vigor desde el ${fechaLey(a.desde)}</p>`}</details>`).join('')}</div>`).join('');
  } catch { box.innerHTML = `<div class="card"><p>No se pudo cargar el articulado. Comprueba la conexión o léelo en su fuente oficial:</p><ul>${TEMA[id].preceptos.map(p => `<li><a href="${urlLey(p.ley)}" target="_blank" rel="noopener">${esc(D.leyes[p.ley].nombre)}</a>, ${D.leyes[p.ley].parte || 'art.'} ${p.arts}</li>`).join('')}</ul></div>`; }
}

/* ── sesiones de preguntas ── */
function empieza(modo, qs, extra = {}) {
  if (!qs.length) return toast('No hay preguntas con esos filtros.');
  if (S.ses?.modo === 'examen' && !S.ses.fin && !confirm('Tienes un simulacro a medias y se perderá. ¿Continuar?')) return;
  const r = rng(uid());
  S.ses = {modo, qs: qs.map(q => ({id: q.id, ord: ordenOpciones(q, r), bloque: q.bloque})), resp: qs.map(() => null), i: 0, inicio: Date.now(), ...extra};
  guardaYa(); ir(modo === 'examen' ? 'simulacro' : 'practica');
}
function practica(tema, fuente, n) {
  const temas = tema ? [tema] : sel().length ? planActual().map(x => x.id) : D.temas.map(x => x.id);
  const l = baraja(banco().filter(q => q.temas.some(x => temas.includes(x)) && (!fuente || q.origen.tipo === fuente)), rng(uid()));
  l.sort((a, b) => (S.hist[a.id]?.v || 0) - (S.hist[b.id]?.v || 0));   // primero las no vistas
  empieza('practica', l.slice(0, n));
}
function simulacro(id, n) {
  const o = OP[id], x = D.temarios[o.tem], tot = x.examen.bloques.reduce((a, b) => a + b.n, 0), age = o.tem === 'age';
  const qs = montaExamen(x, PESOS[o.tem], D.preguntas, n, uid(), age ? (q, b) => q.bof === b : q => q.origen.tipo === 'ley');
  if (qs.length < n) toast(`El banco solo tiene ${qs.length} preguntas para este examen.`);
  empieza('examen', qs, {op: id, minutos: Math.round(x.examen.minutos * qs.length / tot), penal: x.examen.penal});
}
const deSes = () => S.ses.qs.map(x => porId(x.id));
const origenTxt = q => q.origen.tipo === 'age' ? `Examen oficial del Estado de ${q.origen.anio}, pregunta ${q.origen.n}${q.origen.prov ? ' (plantilla provisional)' : ''}` : q.origen.tipo === 'ley' ? 'Redactada con IA y contrastada automáticamente con la ley' : 'Generada con tu IA, sin revisar';
function explica(q) {
  const o = q.origen;
  return `<div class="oa-exp">${o.cita ? `<b>${esc(D.leyes[o.ley].corto)}, ${D.leyes[o.ley].parte || 'artículo'} ${o.art}</b><blockquote>«${esc(o.cita)}»</blockquote><a href="${urlLey(o.ley)}" target="_blank" rel="noopener">${D.leyes[o.ley].norma ? 'Ver el documento oficial' : 'Ver en el BOE'}</a>` : `<b>Respuesta ${o.tipo === 'age' ? 'de la plantilla oficial' : 'propuesta por la IA'}.</b> Repasa el tema: <button class="oa-link" type="button" data-tema="${q.temas[0]}">${esc(TEMA[q.temas[0]].nombre)}</button>`}
  ${o.tipo === 'age' ? `<p class="oa-mini">Comprueba que la norma o el programa no hayan cambiado desde ${o.anio}.</p>` : ''}
  <p class="oa-mini"><a href="https://github.com/${REPO}/issues/new?title=${encodeURIComponent('Error en la pregunta ' + q.id)}&body=${encodeURIComponent(q.enunciado + '\n\nQué está mal:\n')}" target="_blank" rel="noopener">Avisar de un error</a></p></div>`;
}
function vistaPregunta(rev = false) {
  const s = S.ses, i = s.i, x = s.qs[i], q = porId(x.id), r = s.resp[i], ver = rev || (s.modo === 'practica' && r != null), ex = s.modo === 'examen';
  const bl = ex && D.temarios[OP[s.op].tem].examen.bloques, cls = k => !ver ? '' : k === q.correcta - 1 ? ' ok' : k === r ? ' ko' : '';
  return `<div class="oa-q"><div class="oa-fila" style="justify-content:space-between"><b>Pregunta ${i + 1} de ${s.qs.length}</b>${ex && !rev ? '<span class="oa-reloj" id="reloj" role="timer"></span>' : ''}<button class="oa-link" type="button" id="${rev ? 'volverRes' : 'salir'}">${rev ? 'Volver al resultado' : ex ? 'Terminar y corregir' : 'Terminar'}</button></div>
  <p class="oa-mini">${[ex && bl.length > 1 && bl[x.bloque].nombre, (!ex || rev) && origenTxt(q)].filter(Boolean).map(esc).join(' · ')}</p><h3>${esc(q.enunciado)}</h3>
  ${x.ord.map((k, j) => `<button class="oa-o${cls(k)}" type="button" data-resp="${k}" aria-pressed="${r === k}"${ver ? ' disabled' : ''}><b>${'abcd'[j]})</b><span>${esc(q.opciones[k])}${ver && k === q.correcta - 1 ? ' <b>(correcta)</b>' : ver && k === r ? ' <b>(tu respuesta)</b>' : ''}</span></button>`).join('')}
  ${ver ? explica(q) : ''}
  <div class="oa-fila">${i && (ex || rev) ? '<button class="btn btn-ghost" type="button" data-paso="-1">Anterior</button>' : ''}${i < s.qs.length - 1 ? `<button class="btn btn-primary" type="button" data-paso="1">${ver || r != null ? 'Siguiente' : ex ? 'Dejar en blanco' : 'Saltar'}</button>` : !ex && !rev ? '<button class="btn btn-primary" type="button" id="salir2">Ver resumen</button>' : ''}</div>
  ${ex ? `<div class="oa-mapa">${s.qs.map((y, j) => { const z = porId(y.id), a = s.resp[j]; return `<button type="button" data-salta="${j}" class="${a == null ? '' : rev ? (a === z.correcta - 1 ? 'ok' : 'ko') : 'r'}"${j === i ? ' aria-current="true"' : ''} aria-label="Pregunta ${j + 1}${a == null ? ', en blanco' : ''}">${j + 1}</button>`; }).join('')}</div>` : ''}</div>`;
}
let revisando = false;
function repinta() { $('app').innerHTML = revisando ? vistaPregunta(true) : VISTAS[vista](); (TRAS[vista] || (() => {}))(); }
function responde(k) {
  const s = S.ses, q = porId(s.qs[s.i].id);
  if (s.modo === 'practica') { if (s.resp[s.i] != null) return; S.hist[q.id] = registra(S.hist[q.id], k === q.correcta - 1, fechaMadrid()); s.resp[s.i] = k; }
  else s.resp[s.i] = s.resp[s.i] === k ? null : k;   // en el examen, pulsar otra vez deja en blanco
  guardaYa(); repinta();
}
function termina() {
  const s = S.ses, qs = deSes();
  if (s.modo === 'practica') { const p = puntua(qs, s.resp, 0); S.ses = null; guardaYa(); ir('practica'); return toast(`${p.ac} aciertos de ${p.ac + p.fa} respondidas`); }
  if (s.fin) return;
  s.fin = Date.now(); const p = puntua(qs, s.resp, s.penal), hoy = fechaMadrid();
  qs.forEach((q, i) => { if (s.resp[i] != null) S.hist[q.id] = registra(S.hist[q.id], s.resp[i] === q.correcta - 1, hoy); });
  S.examenes.push({f: hoy, op: s.op, n: qs.length, ac: p.ac, fa: p.fa, nota: p.sobre10}); guardaYa(); ir('simulacro');
}
function vistaResultado() {
  const s = S.ses, qs = deSes(), p = puntua(qs, s.resp, s.penal), x = D.temarios[OP[s.op].tem].examen;
  const t = {}; qs.forEach((q, i) => { if (s.resp[i] != null && s.resp[i] !== q.correcta - 1) t[q.temas[0]] = (t[q.temas[0]] || 0) + 1; });
  return `<h1>${p.sobre10.toLocaleString('es-ES')} sobre 10</h1><p class="oa-lede">${esc(OP[s.op].nombre)} · ${Math.max(1, Math.round((s.fin - s.inicio) / 60000))} de ${s.minutos} minutos</p>
  <div class="card oa-cifras"><div><b>${p.ac}</b>aciertos</div><div><b>${p.fa}</b>fallos</div><div><b>${p.bl}</b>en blanco</div><div><b>${p.neta.toLocaleString('es-ES')}</b>netas de ${qs.length}</div></div>
  ${x.bloques.length > 1 ? `<div class="card"><h3>Por bloques</h3>${x.bloques.map((b, i) => { const ix = s.qs.map((y, j) => j).filter(j => s.qs[j].bloque === i), z = puntua(ix.map(j => qs[j]), ix.map(j => s.resp[j]), s.penal); return ix.length ? `<p>${esc(b.nombre)}: <b>${z.neta.toLocaleString('es-ES')}</b> netas de ${ix.length}</p>` : ''; }).join('')}</div>` : ''}
  ${Object.keys(t).length ? `<div class="card"><h3>Dónde has fallado más</h3>${Object.entries(t).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, n]) => `<p>${n} ${n === 1 ? 'fallo' : 'fallos'} · <button class="oa-link" type="button" data-tema="${k}">${esc(TEMA[k].nombre)}</button></p>`).join('')}</div>` : ''}
  <div class="oa-fila"><button class="btn btn-primary" type="button" id="revisar">Revisar las preguntas</button><button class="btn btn-ghost" type="button" id="otro">Hacer otro simulacro</button></div>
  <p class="oa-mini">Es una nota orientativa: cada tribunal aplica su propia fórmula y sus mínimos.</p>`;
}
const TRAS = {
  inicio: () => { $('muns').innerHTML = listaMun(); $('busca').oninput = $('soloConv').onchange = $('prov').onchange = () => { $('muns').innerHTML = listaMun(); }; },
  temario: () => { if (arg) { cargaLey(arg); cargaVideo(arg); cargaAudio(arg); } },
  simulacro: () => {
    clearInterval(reloj); const s = S.ses; if (!s || s.modo !== 'examen' || s.fin || !$('reloj')) return;
    const tic = () => { const q = s.minutos * 60 - (Date.now() - s.inicio) / 1000; if (q <= 0) { clearInterval(reloj); toast('Se acabó el tiempo'); return termina(); } if ($('reloj')) $('reloj').textContent = mmss(Math.floor(q)); };
    tic(); if (!s.fin) reloj = setInterval(tic, 1000);
  },
  ia: () => { $('iaProv').onchange = e => { localStorage.setItem(APP + '_prov', e.target.value); pinta(); }; },
  datos: () => { $('impo').onchange = async e => {
    try { const j = JSON.parse(await e.target.files[0].text()); if (j.app !== APP || !Array.isArray(j.S?.ops) || typeof j.S.hist !== 'object') throw 0; S = {...structuredClone(VACIO), ...j.S}; await guardaYa(); toast('Copia recuperada'); pinta(); } catch { toast('Ese fichero no es una copia de OráculoAuxiliar.'); } }; }
};

/* ── generador con IA ── */
async function genera(id) {
  const out = $('iaOut'), btn = $('iaGen'), x = TEMA[id], di = h => { if (out.isConnected) out.innerHTML = `<p>${h}</p>`; };
  if (!getKey()) return toast('Guarda primero tu clave de IA.');
  btn.disabled = true;
  try {
    let arts = null, ley = '';
    if (x.preceptos.length) {
      arts = {}; let tam = 0;
      for (const a of baraja((await textos(id)).flatMap(l => l.arts.map(z => ({k: `${l.ley}:${z.n}`, tx: [z.titulo, ...z.p].join(' ')}))), rng(uid()))) if (tam + a.tx.length < 14000) { arts[a.k] = a.tx; tam += a.tx.length; }
      ley = Object.entries(arts).map(([k, tx]) => `[${k}] ${tx}`).join('\n\n');
    }
    di('<span class="spin"></span> Redactando…');
    const j = await llmJSON([{role: 'system', content: 'Eres preparador de oposiciones de auxiliar administrativo en España. Redactas preguntas tipo test claras, con cuatro opciones y una única correcta. Los distractores son verosímiles pero inequívocamente falsos.'},
      {role: 'user', content: `Tema: ${x.nombre}.\n${ley ? `Usa SOLO estos artículos. Cada uno empieza por [LEY:número]:\n\n${ley}\n\n` : `Contenido: ${x.ideas.join(' ')}\n\n`}Escribe 5 preguntas. Devuelve JSON: {"preguntas":[{"enunciado":"","opciones":["","","",""],"correcta":1${ley ? ',"ley":"LEY","art":"número","cita":"frase copiada literalmente del artículo que demuestra la respuesta"' : ''}}]}. "correcta" es la posición de 1 a 4.`}], {max: 4000});
    const no = [], ok = []; for (const g of j.preguntas || []) { if (g && g.ley) { g.ley = String(g.ley); g.art = String(g.art); } const m = rechaza(g, arts, [...banco(), ...ok]); m ? no.push(m) : ok.push(g); }
    let buenas = [];
    if (ok.length) {
      di('<span class="spin"></span> Resolviéndolas a ciegas para comprobarlas…');
      const r = rng(uid()), ord = ok.map(() => baraja([0, 1, 2, 3], r));
      const v = await llmJSON([{role: 'user', content: `${ley ? `Artículos de referencia:\n\n${[...new Set(ok.map(g => `${g.ley}:${g.art}`))].map(k => arts[k]).join('\n\n')}\n\n` : ''}Responde a estas preguntas. Si alguna tiene más de una respuesta correcta o ninguna, pon 0.\n\n${ok.map((g, i) => `${i + 1}. ${g.enunciado}\n${ord[i].map((k, p) => `${p + 1}) ${g.opciones[k]}`).join('\n')}`).join('\n\n')}\n\nDevuelve JSON: {"respuestas":[números]}`}], {max: 1500});
      ok.forEach((g, i) => { const e = Number((v.respuestas || [])[i]); if (e >= 1 && e <= 4 && ord[i][e - 1] === g.correcta - 1) buenas.push(g); else no.push('la comprobación a ciegas no coincidió'); });
    }
    S.gen.push(...buenas.map(g => ({id: uid('ia-'), temas: [id], enunciado: g.enunciado, opciones: g.opciones, correcta: g.correcta, origen: ley ? {tipo: 'ia', ley: g.ley, art: g.art, cita: g.cita} : {tipo: 'ia'}})));
    await guardaYa(); toast(cuantas(buenas.length, 'pregunta guardada', 'preguntas guardadas'));
    if (vista === 'ia') { arg = id; pinta(); $('iaOut').innerHTML = `<p><b>Aceptadas: ${buenas.length}. Descartadas: ${no.length}.</b></p>${no.length ? `<ul>${[...new Set(no)].map(m => `<li>Descartada: ${esc(m)}</li>`).join('')}</ul>` : ''}`; }
  } catch (e) { di(esc(e.message)); } finally { btn.disabled = false; }
}

/* ── eventos ── */
document.addEventListener('change', e => {
  const id = e.target.dataset?.op; if (!id) return;
  S.ops = e.target.checked ? [...S.ops, id] : S.ops.filter(x => x !== id); guardaYa(); $('pie').innerHTML = pieInicio();
});
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.ir) { revisando = false; return ir(d.ir); }
  if (d.tema) { revisando = false; return ir('temario', d.tema); }
  if (d.prac) { if (S.ses?.modo === 'practica') S.ses = null; return ir('practica', d.prac); }
  if (d.ia) return ir('ia', d.ia);
  if (d.repaso) return empieza('practica', pendientes(S.hist, fechaMadrid()).map(porId).filter(Boolean).slice(0, 20));
  if (d.sim) return simulacro(d.sim, +d.n);
  if (d.resp) return responde(+d.resp);
  if (d.paso) { S.ses.i += +d.paso; guardaYa(); repinta(); return scrollTo(0, 0); }
  if (d.salta) { S.ses.i = +d.salta; guardaYa(); repinta(); return scrollTo(0, 0); }
  const f = {
    empPrac: () => practica($('pTema').value, $('pFuente').value, +$('pN').value),
    salir: () => { if (S.ses.modo === 'examen' && S.ses.resp.includes(null) && !confirm('Quedan preguntas en blanco. ¿Terminar y corregir?')) return; termina(); }, salir2: termina,
    revisar: () => { revisando = true; S.ses.i = 0; repinta(); scrollTo(0, 0); }, volverRes: () => { revisando = false; repinta(); }, otro: () => { S.ses = null; guardaYa(); pinta(); },
    iaGuarda: () => { const p = $('iaProv').value; localStorage.setItem(PROV[p].k, $('iaKey').value.trim()); localStorage.setItem(`${APP}_model_${p}`, $('iaMod').value.trim()); toast('Clave guardada en este navegador'); },
    iaGen: () => genera($('iaTema').value), iaPrac: () => practica('', 'ia', 20),
    iaBorra: () => { if (confirm('¿Borrar todas tus preguntas generadas?')) { S.gen = []; if (S.ses && S.ses.qs.some(q => !porId(q.id))) S.ses = null; guardaYa(); pinta(); } },
    expo: () => dl(`oraculoauxiliar-${fechaMadrid()}.json`, JSON.stringify({app: APP, S}), 'application/json'),
    borra: () => { if (confirm('Se borrarán tus oposiciones, respuestas y simulacros. No se puede deshacer. ¿Continuar?')) { S = structuredClone(VACIO); guardaYa(); pinta(); } }
  }[b.id];
  if (f) f();
});
(async () => {
  S = {...structuredClone(VACIO), ...(await cargaEstado() || {})};
  if (S.ses && S.ses.qs.some(q => !porId(q.id))) S.ses = null;   // el banco cambió y alguna pregunta ya no existe
  if (S.ops.length) vista = 'plan';
  pinta();
  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js');
})();
