"""Genera data/temas.json (temas comunes) y data/oposiciones.json (temarios oficiales y su correspondencia con los temas comunes).
Los textos oficiales de Generalitat y Crevillent se leen de data/temarios/*.txt, copiados de sus boletines."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent

# id | área | nombre | preceptos que se muestran para estudiar
T = '''ce-derechos|Constitución|Constitución: principios, derechos y deberes|CE:1-55
ce-corona|Constitución|La Corona, el Tribunal Constitucional, el Defensor del Pueblo y la reforma|CE:56-65,159-169;LODP:1-9
ce-cortes|Constitución|Las Cortes Generales y la elaboración de las leyes|CE:66-96
ce-gobierno|Constitución|El Gobierno y su relación con las Cortes|CE:97-116
ce-judicial|Constitución|El Poder Judicial|CE:117-127
ce-territorial|Constitución|La organización territorial del Estado|CE:137-158
ue|Constitución|La Unión Europea|
eacv|Comunitat Valenciana|El Estatut d'Autonomia|EACV:1-61
consell|Comunitat Valenciana|El Consell y el President (Ley 5/1983)|LCONSELL:1-78
fuentes|Derecho administrativo|Las fuentes del Derecho Administrativo y la potestad reglamentaria|CE:9,103,105,106;L39:127-133
lpac-interesados|Derecho administrativo|Los interesados: capacidad, representación, identificación y firma|L39:1-12,28
lpac-actos|Derecho administrativo|Actividad administrativa, plazos y actos administrativos|L39:13-52
lpac-procedimiento|Derecho administrativo|El procedimiento administrativo común y sus fases|L39:53-105
lpac-recursos|Derecho administrativo|La revisión de oficio y los recursos administrativos|L39:106-126
lrjsp|Derecho administrativo|Órganos, competencia y relaciones entre Administraciones (Ley 40/2015)|L40:1-24,140-142
sancionadora|Derecho administrativo|La potestad sancionadora y la responsabilidad patrimonial|L40:25-37
contencioso|Derecho administrativo|El recurso contencioso-administrativo (Ley 29/1998)|LJCA:1-3,6-10,18-20,23,25-30,43-47,51-56,60,67-72,78,103-104
subvenciones|Derecho administrativo|Las subvenciones públicas|LGS:1-3,8-19,22-31,36-40
contratos|Derecho administrativo|Los contratos del sector público|LCSP:1-3,12-18,24-29,116-120,131,156,159
ebep|Empleo público|El personal al servicio de las Administraciones (TREBEP)|EBEP:1-14,47-56,59-68,74,76,85-98
funcion-publica-cv|Empleo público|La función pública valenciana (Ley 4/2021)|LFPV:1-24,43-47,68-105,166-180
municipio|Administración local|El municipio: territorio, población y padrón|LBRL:1-18
org-municipal|Administración local|La organización y las competencias municipales|LBRL:19-28,31-36;LRLCV:26-38
organos-locales|Administración local|Órganos colegiados locales, ordenanzas y acuerdos|LBRL:46-54,65-70
haciendas|Administración local|Haciendas locales y presupuesto municipal|LRHL:1-3,15-27,56-59,162-193,208-212
bienes-servicios|Administración local|Bienes, licencias y servicios públicos locales|LBRL:79-87
otras-entidades|Administración local|La provincia, las mancomunidades y otras entidades locales|LBRL:3,31-44;L40:118-127;LMCV:1-5,9-11,18-20
control-tesoreria|Administración local|Tesorería, contabilidad y control interno local|LRHL:194-223;RCIL:1-4,7,10-12,15,29,37,38
urbanismo|Administración local|Urbanismo: planes, licencias y disciplina|LOTUP:2,14,20,28,40,61,85,114-115,186-187,232-235,238-241,244,252,255-257,264-266,270-271,286
licencias-ambientales|Administración local|Licencias y declaraciones ambientales (Ley 6/2014)|LPCA:1-4,13,50-53,55,58-61,65-73
presupuesto-gva|Presupuestos|El presupuesto de la Generalitat|LHPCV:25-51,56-65
presupuesto-estado|Presupuestos|El presupuesto del Estado|CE:133-136
age-organizacion|Administración del Estado|La Administración General del Estado|L40:54-80;LGOB:1-13
gobierno-abierto|Administración del Estado|Gobierno Abierto y Agenda 2030|
transparencia|Derechos y prevención|Transparencia y acceso a la información|LTBG:1-24
datos|Derechos y prevención|La protección de datos personales|LOPD:1-18
igualdad|Derechos y prevención|Igualdad, violencia de género y no discriminación|LOI:1-22,51;LOVG:1-3,17-27;LTRANS:1-16
prl|Derechos y prevención|La prevención de riesgos laborales|LPRL:1-4,14-29,33-40
admin-electronica|Oficina y atención|Administración electrónica, registro y sede|L39:16,31,41,43,70;L40:38-46
atencion|Oficina y atención|La atención al público y la información administrativa|
archivo|Oficina y atención|Documento, registro y archivo|L39:16,17,26,27
losu-sistema|Universidad|El sistema universitario y la autonomía de las universidades (LOSU)|LOSU:1-5,14-17
losu-gobierno|Universidad|El gobierno y la gestión de las universidades públicas (LOSU)|LOSU:38-54,57,89-94
losu-estudios|Universidad|Los títulos universitarios y los derechos del estudiantado|LOSU:7-9,31-37;RDEU:3-5,9-20,36-37
personal-investigador|Universidad|El personal investigador (Ley 14/2011)|LCTI:12-16,20-23
umh-estatutos|Universidad|Los Estatutos y los órganos de gobierno de la UMH|EUMH:1,2,7,8,10-13,17,22-27,33-36,38,83,117,123-126,134
umh-organizacion|Universidad|UMH: Defensor, representación y campus|EUMH:61-62,68,74-76,131-133;DEFEN:1-21;DELEG:1-4,10,16,19,22;CAMPUS:1-3
umh-calidad|Universidad|UMH: Plan Director y evaluación del desempeño|PD7:1-5;EVD:1-21
umh-grados|Universidad|UMH: grados, permanencia, créditos y precios|CAMPUS:4;PERM:1-8;RECON:1-9;D101:1-13
umh-presupuesto|Universidad|UMH: bases de ejecución del presupuesto|BUMH:1-20,28-29,36-37,46-59,65,69-71;ARUMH:1-12
umh-ayudas-convenios|Universidad|UMH: subvenciones y convenios|BUMH:23;SUBV:1-8;PES:1-5;CONV:1-12
umh-tramites|Universidad|UMH: el Boletín Oficial (BOUMH)|BOUMH:1-8
umh-contratos|Universidad|UMH: contratos menores|BUMH:21;CMUMH:11-16;EUMH:125
uv-estatutos-1|Universidad|Estatutos de la Universitat de València: estructura|EUV:1-4,14-20,24,25,27,28,32,34-38,51-58,77-80
uv-estatutos-2|Universidad|Estatutos de la Universitat de València: gobierno y Sindicatura|EUV:81-90,95-101,103-107,116-118,120-124,142-144,224-228,234-237
uv-presupuesto|Universidad|Universitat de València: ejecución del presupuesto|RUV:1-8,10-15,18-23,33,50-52
informatica|Informática|Informática básica y seguridad digital|
windows|Informática|Windows 11 y gestión de archivos|
word|Informática|Procesador de textos: Word|
excel|Informática|Hoja de cálculo: Excel|
access|Informática|Bases de datos: Access|
correo-internet|Informática|Correo, Teams e Internet|
ia-generativa|Informática|Inteligencia artificial generativa en la oficina|LOPD:5,11;L40:41
psicotecnicos|Psicotécnicos|Pruebas psicotécnicas|'''

# Ideas clave de los temas que no se estudian en una ley (elaboración propia, sin valor oficial)
IDEAS = {
 'ue': ['Instituciones (art. 13 TUE): Parlamento Europeo, Consejo Europeo, Consejo, Comisión, Tribunal de Justicia, Banco Central Europeo y Tribunal de Cuentas.',
        'Actos jurídicos (art. 288 TFUE): reglamento (obligatorio y directamente aplicable), directiva (obliga al resultado), decisión (obligatoria para sus destinatarios), recomendación y dictamen (no vinculantes).',
        'Procedimiento legislativo ordinario: el Parlamento Europeo y el Consejo adoptan conjuntamente el acto a propuesta de la Comisión.'],
 'gobierno-abierto': ['Pilares del Gobierno Abierto: transparencia, participación, rendición de cuentas y colaboración.', 'La Agenda 2030 de Naciones Unidas (2015) tiene 17 Objetivos de Desarrollo Sostenible.'],
 'atencion': ['Fases de la atención: acogida, escucha, respuesta y despedida.', 'Escucha activa: atender, no interrumpir, reformular y confirmar lo entendido.', 'Ante una queja: calma, sin discutir, explicar los cauces formales y dejar constancia.', 'Trato a personas con discapacidad: dirigirse a la persona, no a su acompañante, y ofrecer ayuda antes de darla.'],
 'informatica': ['Hardware es la parte física; software, los programas.', '1 byte = 8 bits. La memoria RAM es volátil; el disco conserva los datos.', 'Phishing: suplantación para robar datos. No abras enlaces inesperados y comprueba el remitente.', 'Contraseñas largas, únicas y con doble factor.'],
 'windows': ['Windows + E abre el Explorador de archivos; Windows + L bloquea el equipo; Windows + D muestra el escritorio.', 'Ctrl + C copia, Ctrl + X corta, Ctrl + V pega y Ctrl + Z deshace.', 'Mayús + Supr borra sin pasar por la Papelera.', 'F2 cambia el nombre del archivo seleccionado.', 'Windows + Mayús + S abre el recorte de pantalla.'],
 'word': ['En español: Ctrl + N negrita, Ctrl + K cursiva, Ctrl + S subrayado, Ctrl + G guardar.', 'Combinar correspondencia está en la ficha Correspondencia.', 'Los saltos de sección permiten cambiar márgenes, orientación o encabezados en parte del documento.', 'Los estilos permiten generar la tabla de contenido.'],
 'excel': ['Toda fórmula empieza por =.', 'Referencia relativa: A1. Absoluta: $A$1. F4 alterna entre ellas.', 'Funciones básicas: SUMA, PROMEDIO, CONTAR, CONTARA, MAX, MIN, SI, BUSCARV.', 'Errores: #¡DIV/0! (división por cero), #¿NOMBRE? (nombre no reconocido), #¡REF! (referencia no válida).'],
 'access': ['Objetos: tablas, consultas, formularios, informes, macros y módulos.', 'La clave principal identifica cada registro sin repeticiones.', 'Las relaciones pueden ser de uno a uno, de uno a varios o de varios a varios.'],
 'correo-internet': ['CC envía copia visible; CCO, copia oculta a los demás destinatarios.', 'Responder a todos escribe al remitente y al resto de destinatarios visibles.', 'HTTPS cifra la comunicación entre el navegador y el sitio web.', 'En Teams, @mención avisa a una persona o a un canal.'],
 'ia-generativa': ['Una IA generativa produce texto, imágenes o tablas a partir de una instrucción, llamada prompt.', 'Puede inventar datos con total seguridad: eso se llama alucinación. Comprueba siempre cifras, nombres y artículos.', 'No escribas datos personales ni confidenciales en una herramienta que tu organización no haya autorizado.', 'NotebookLM responde a partir de los documentos que tú le das; ChatGPT, Gemini y Copilot son asistentes de uso general.'],
 'psicotecnicos': ['Practica con tiempo: no te atasques en una pregunta.', 'Series: prueba diferencias, multiplicaciones y series intercaladas.', 'Orden alfabético: compara letra a letra; lo más corto va antes si es igual hasta ahí.'],
 'presupuesto-estado': ['Elaboración: el Gobierno. Examen, enmienda y aprobación: las Cortes Generales (art. 134 CE).', 'Fases del gasto: aprobación, compromiso, reconocimiento de la obligación, ordenación del pago y pago material.'],
 'archivo': ['Por su etapa: archivo de gestión, archivo intermedio y archivo histórico.', 'Sistemas de ordenación habituales: alfabético, numérico, cronológico, geográfico y por materias.'],
}
temas = []
for l in T.split('\n'):
    i, area, nombre, pre = l.split('|')
    temas.append({'id': i, 'area': area, 'nombre': nombre, 'preceptos': [dict(zip(('ley', 'arts'), p.split(':'))) for p in pre.split(';') if p], 'ideas': IDEAS.get(i, [])})
IDS = {t['id'] for t in temas}

AGE = {'b1-01': 'ce-derechos', 'b1-02': 'ce-corona', 'b1-03': 'ce-cortes ce-corona', 'b1-04': 'ce-judicial', 'b1-05': 'ce-gobierno', 'b1-06': 'gobierno-abierto', 'b1-07': 'transparencia', 'b1-08': 'age-organizacion',
       'b1-09': 'ce-territorial', 'b1-10': 'ue', 'b1-11': 'lpac-interesados lpac-actos lpac-procedimiento lpac-recursos lrjsp', 'b1-12': 'datos', 'b1-13': 'ebep', 'b1-14': 'ebep', 'b1-15': 'presupuesto-estado', 'b1-16': 'igualdad',
       'psico-admin': 'psicotecnicos', 'psico-num': 'psicotecnicos', 'psico-verbal': 'psicotecnicos', 'b2-01': 'atencion', 'b2-02': 'atencion', 'b2-03': 'archivo', 'b2-04': 'admin-electronica', 'b2-05': 'informatica',
       'b2-06': 'windows', 'b2-07': 'windows', 'b2-08': 'word', 'b2-09': 'excel', 'b2-10': 'access', 'b2-11': 'correo-internet', 'b2-12': 'correo-internet'}
GVA = ['ce-derechos ce-territorial', 'ce-corona ce-cortes', 'ce-gobierno ce-judicial', 'eacv', 'consell', 'consell', 'ue', 'igualdad', 'transparencia datos', 'prl',
       'lpac-interesados lpac-actos', 'lpac-procedimiento lpac-recursos', 'lrjsp', 'contratos', 'funcion-publica-cv', 'funcion-publica-cv', 'presupuesto-gva', 'presupuesto-gva', 'admin-electronica', 'atencion',
       'windows', 'correo-internet', 'word excel', 'informatica']
CREV = ['ce-derechos ce-corona', 'ce-cortes', 'ce-gobierno', 'ce-territorial eacv', 'lrjsp ce-gobierno', 'fuentes', 'transparencia datos', 'lpac-interesados', 'lpac-actos', 'lpac-procedimiento', 'lpac-recursos fuentes contencioso', 'lrjsp', 'municipio',
        'municipio', 'org-municipal', 'organos-locales', 'organos-locales', 'ebep', 'contratos', 'bienes-servicios', 'haciendas', 'haciendas', 'bienes-servicios', 'igualdad', 'admin-electronica lrjsp', 'atencion', 'word excel correo-internet admin-electronica']
PETRER = ['ce-derechos', 'ce-territorial eacv', 'municipio', 'org-municipal organos-locales', 'fuentes organos-locales', 'lpac-interesados', 'lpac-actos', 'lpac-interesados lpac-procedimiento', 'lpac-procedimiento', 'lpac-actos lpac-recursos',
          'haciendas', 'ebep', 'bienes-servicios', 'transparencia datos', 'prl', 'igualdad', 'atencion', 'word excel correo-internet admin-electronica', 'subvenciones', 'contratos']
TORREVIEJA = ['ce-derechos ce-corona', 'ce-corona ce-cortes', 'ce-gobierno ce-judicial', 'ce-territorial', 'fuentes', 'eacv', 'eacv', 'ue', 'lpac-interesados', 'lpac-actos', 'lpac-actos', 'lpac-actos lpac-recursos', 'lpac-procedimiento', 'lpac-recursos',
              'admin-electronica', 'sancionadora', 'sancionadora', 'municipio', 'municipio', 'org-municipal', 'organos-locales', 'organos-locales', 'archivo', 'ebep', 'ebep', 'bienes-servicios', 'contratos', 'contratos', 'haciendas', 'haciendas', 'datos', 'transparencia', 'igualdad']
LOCAL = '''La Constitución Española de 1978: principios generales, derechos y deberes fundamentales|ce-derechos
La Corona, las Cortes Generales, el Gobierno y el Poder Judicial|ce-corona ce-cortes ce-gobierno ce-judicial
La organización territorial del Estado. El Estatut d'Autonomia de la Comunitat Valenciana|ce-territorial eacv
Las fuentes del Derecho Administrativo. La potestad reglamentaria|fuentes
Los interesados en el procedimiento administrativo|lpac-interesados
Los actos administrativos. Términos y plazos. La notificación|lpac-actos
El procedimiento administrativo común: fases|lpac-procedimiento
La revisión de oficio y los recursos administrativos|lpac-recursos
Los órganos administrativos y la competencia|lrjsp
El municipio: término municipal, población y padrón|municipio
La organización y las competencias municipales|org-municipal
Funcionamiento de los órganos colegiados locales. Ordenanzas y reglamentos|organos-locales
El personal al servicio de las entidades locales|ebep
Los contratos del sector público|contratos
Los bienes y los servicios públicos locales|bienes-servicios
Las haciendas locales y el presupuesto municipal|haciendas
Transparencia y protección de datos personales|transparencia datos
Igualdad entre mujeres y hombres. Prevención de riesgos laborales|igualdad prl
Administración electrónica, registro y atención al público|admin-electronica atencion archivo
Informática: Windows, Word, Excel, correo electrónico e Internet|windows word excel correo-internet'''


# Bases publicadas íntegras en el BOP de Alicante. Los temas están en data/temarios/<archivo>.txt: número|texto|temas comunes.
# clave en la app | archivo | nombre | BOP (fecha_número) | edicto | preguntas por bloque | minutos | penalización | nota
BOP = '''diputacion provincial de alicante|diputacion|la Diputación de Alicante|2025-06-25_118|4574|60|60|1/3|60 minutos es el mínimo que fijan las bases.
diputacion provincial de alicante consorcio provincial para el servicio de extincion de incendios y salvamento|consorcio-bomberos|el Consorcio Provincial de Bomberos de Alicante|2024-05-28_101|3715|50:1-17,25:18-20|90|1/4|Reúne los dos ejercicios de test: temario general (50 preguntas, 60 minutos) y ofimática (hasta 25 preguntas, 30 minutos).
santa pola|santa-pola|Santa Pola|2026-04-20_72|2196|100|100|1/3|Tiempo ampliado de 60 a 100 minutos en el BOP núm. 132, de 16/7/2026. El ejercicio práctico tiene su propio temario en el anexo II.
cox|cox|Cox|2026-08-03_144|5850|40|60|1/4|
beniarres|beniarres|Beniarrés|2026-05-21_94|3815|40|60|1/3|
elda|elda|Elda|2025-11-13_217|8343|50|60|1/3|El segundo ejercicio son dos supuestos prácticos tipo test. La promoción interna tiene otro temario.
orihuela|orihuela|Orihuela|2026-03-02_41|572|50|90|1/3|Las bases dejan la penalización al tribunal: un tercio es un supuesto de esta app. El temario es el de la plaza de 2026.
almoradi|almoradi|Almoradí|2025-05-21_95|3500|50|60|1/4|
granja de rocamora|granja-de-rocamora|Granja de Rocamora|2026-01-12_6|83|40|60|0.4|La segunda prueba es otro test, de 10 preguntas, sobre procesador de textos y correo.
bolulla|bolulla|Bolulla|2025-12-17_240|9262|50:I.1-I.8,50:II.1-II.12|120|1/4|Reúne los dos ejercicios de test, de 50 preguntas y una hora cada uno.
callosa d en sarria|callosa-d-en-sarria|Callosa d'en Sarrià|2025-11-27_227|8630|50:I.1-I.20,50:II.1-II.14|120|1/4|Reúne las dos partes de test, de 50 preguntas y una hora cada una.
montesinos los|los-montesinos|Los Montesinos|2025-09-24_182|6958|50|60|1/4|Las bases no fijan la duración: 60 minutos es un supuesto de esta app.
benissa|benissa|Benissa|2025-09-29_185|6979|40|45|0.5|45 minutos es el mínimo que fijan las bases.
sant joan d alacant|sant-joan-d-alacant|Sant Joan d'Alacant|2025-07-22_137|5407|40:1-10,25:11-24|105|1/3|Reúne los dos ejercicios de test: temas 1 a 10 (60 minutos) y 11 a 24 (45 minutos). Las bases no incluyen en ellos los temas 25 y 26.
verger el|verger-el|El Verger|2025-07-07_126|4929|50|120|1/3|120 minutos es el máximo que fijan las bases.
mutxamel|mutxamel|Mutxamel|2025-05-02_82|2907|30|45|1/3|45 minutos es el mínimo que fijan las bases.
sax|sax|Sax|2025-05-07_85|2876|50|70|1/3|En el examen real cada pregunta tiene tres respuestas, no cuatro.
dolores|dolores|Dolores|2024-12-27_248|10580|50|60|1/4|El segundo ejercicio es un supuesto práctico tipo test.
canada|canada|Cañada|2025-01-29_19|559|50|60|1/4|El segundo ejercicio es otro test de 50 preguntas sobre casos prácticos.
banyeres de mariola|banyeres|Banyeres de Mariola|2024-11-22_225|9260|50|60|0.3|60 minutos es el mínimo que fijan las bases.
muro de alcoy|muro|Muro de Alcoy|2024-10-23_204|8108|30|60|1/3|30 preguntas y una hora son los máximos que fijan las bases.
altea|altea|Altea|2024-08-02_148|6057|60|90|1/3|La promoción interna de 2026 tiene otro temario.
alguena|alguena|Algueña|2022-12-30_248|11225|45|90|1/3|Los 90 minutos incluyen también los supuestos prácticos. Fue un proceso de estabilización.
hondon de los frailes|hondon-frailes|Hondón de los Frailes|2022-12-30_248|11229|45|90|1/3|Los 90 minutos incluyen también los supuestos prácticos. Fue un proceso de estabilización.
nucia la|la-nucia|La Nucia|2024-07-08_129|5258|50|60|1/3|
guardamar del segura|guardamar|Guardamar del Segura|2024-07-04_127|5141|50:1-20,30:21-26|80|1/4|Reúne los dos ejercicios de test. La duración la fija el tribunal: 80 minutos es un supuesto de esta app.
jacarilla|jacarilla|Jacarilla|2024-06-12_112|4465|40|60|0.3|Fue un proceso de estabilización.
monforte del cid|monforte|Monforte del Cid|2024-06-13_113|2683|50|60|0|Los fallos no restan.
polop|polop|Polop|2024-06-05_107|4350|80|100|1/4|100 minutos es el mínimo que fijan las bases.
albatera|albatera|Albatera|2024-03-20_56|1712|75|85|1/3|
pilar de la horadada|pilar-de-la-horadada|Pilar de la Horadada|2026-04-20_72|2512|50|70|1/3|
campello el|el-campello|El Campello|2026-08-27_162|6378|50|60|1/3|Las bases permiten hasta 180 minutos: 60 es un supuesto de esta app. El segundo ejercicio incluye 10 supuestos tipo test y competencias digitales.
denia|denia|Dénia|2025-12-22_243|9139|40:1-10|60|1/4|60 minutos es el mínimo que fijan las bases. El test cubre los temas 1 a 10; la segunda prueba, supuestos sobre los temas 11 a 24.
benidorm|benidorm|Benidorm|2025-06-04_105|3988|25:1-7|45|1/4|25 preguntas y 45 minutos son los máximos que fijan las bases. El test cubre los temas 1 a 7; el segundo ejercicio es un supuesto práctico.
gata de gorgos|gata-de-gorgos|Gata de Gorgos|2026-03-27_59|2036|50|60|1/3|El examen real no es tipo test: se desarrolla un tema por escrito y se resuelve un supuesto práctico. Este simulacro solo sirve de repaso.
teulada|teulada|Teulada|2024-08-22_161|6488|50|60|1/3|El examen real no es tipo test: son 10 preguntas escritas y dos supuestos prácticos. Este simulacro solo sirve de repaso.
monover monovar|monover|Monòver|2025-04-11_70|2301|50|90|1/3|90 minutos es el máximo que fijan las bases. El segundo ejercicio son supuestos prácticos escritos.
alacant alicante|alicante|Alicante|2025-01-17_11|105|30:1-13,25:14-25|85|1/3|Reúne los dos ejercicios de test: temas 1 a 13 (30 preguntas, 45 minutos) y 14 a 25 (25 preguntas, 40 minutos), que son los máximos de las bases. El tercero es un supuesto práctico de cinco preguntas. El tema 16 incorpora la rectificación del 11/2/2025.
elx elche|elche|Elche|2023-12-28_247|10962|40|50|1/4|Son las bases de cinco plazas reservadas a personas con discapacidad física o sensorial. No fijan la duración: 50 minutos es un supuesto de esta app. El segundo ejercicio es práctico, con Word y Excel.
rojales|rojales|Rojales|2026-08-19_156|6332|50|75|1/3|Ejercicio único: 30 preguntas de test y 20 más sobre supuestos prácticos. 75 minutos es el máximo que fijan las bases. Es una bolsa de trabajo.
poblets els|els-poblets|Els Poblets|2026-05-25_96|3895|50|60|0.33|60 minutos es el mínimo que fijan las bases. En el examen real cada pregunta tiene tres respuestas, no cuatro.
atzubia l|atzubia|l'Atzúbia|2026-05-21_94|3797|50|60|1/3|El examen real no es tipo test: son dos supuestos prácticos escritos en 90 minutos. Este simulacro solo sirve de repaso.
vall de gallinera la|vall-de-gallinera|la Vall de Gallinera|2026-01-16_10|214|50|60|1/3|El examen real no es tipo test: son dos supuestos prácticos escritos en 90 minutos. Este simulacro solo sirve de repaso.
salinas|salinas|Salinas|2025-10-07_191|7314|60|75|1/4|75 minutos es el mínimo que fijan las bases. El puesto se llama gestor administrativo (subescala auxiliar, C2) y es una bolsa de trabajo.
beniarda|beniarda|Beniardà|2025-09-22_180|6869|50|60|1/4|Ejercicio único. 60 minutos es el mínimo que fijan las bases. Es una interinidad.
busot|busot|Busot|2023-11-23_225|9996|40|40|0.01/1.5|Ejercicio único. 40 minutos es el mínimo que fijan las bases. Cada fallo resta solo 0,01 puntos y cada acierto suma 1,5.
biar|biar|Biar|2023-08-08_152|6920|25|30|1/4|30 minutos es el mínimo que fijan las bases.
xixona jijona|xixona|Xixona|2023-08-07_151|6904|50|50|1/3|Ejercicio único. 50 minutos es el mínimo que fijan las bases. Es una bolsa de trabajo.
onil|onil|Onil|2023-06-22_120|4678|50|60|1/4|Las bases no fijan la duración: 60 minutos es un supuesto de esta app.
calp|calp|Calp|2023-03-15_52|1307|50|60|0.3|60 minutos es el máximo que fijan las bases. La promoción interna de 2023 tiene otro temario.
benifallim|benifallim|Benifallim|2022-12-27_245|10848|50|60|0.5|Las bases no fijan la duración: 60 minutos es un supuesto de esta app. En el examen real también restan las respuestas en blanco (0,05 puntos cada una).
catral|catral|Catral|2022-12-27_245|10946|60|60|1/3|Las bases dejan la penalización al tribunal: un tercio es un supuesto de esta app. Fue un proceso de estabilización.
alfas del pi l|alfas-del-pi|l'Alfàs del Pi|2022-11-04_210|8332|50|60|1/3|El examen real no es tipo test: se expone un tema oralmente y se resuelve un supuesto práctico. Este simulacro solo sirve de repaso.
formentera del segura|formentera|Formentera del Segura|2022-07-26_140|5297|40|50|0.2|Las bases no fijan la duración: 50 minutos es un supuesto de esta app. El segundo ejercicio son supuestos prácticos tipo test.
san fulgencio|san-fulgencio|San Fulgencio|2021-12-22_242|12197|60|75|1/3|El segundo ejercicio son casos prácticos.
redovan|redovan|Redován|2021-07-15_132|8246|50|90|0|Los fallos no restan. 90 minutos es el máximo que fijan las bases. Fue una consolidación de empleo temporal.
beneixama|beneixama|Beneixama|2021-05-28_100|6845|60|90|1/3|90 minutos es el máximo que fijan las bases. El segundo ejercicio son supuestos prácticos.
cocentaina|cocentaina|Cocentaina|2021-01-04_1|12744|50|60|1/3|El examen real no es tipo test: se desarrollan dos temas por escrito y se hace una prueba de informática. Este simulacro solo sirve de repaso.'''
# Temarios que solo valen para promoción interna, y los que no tienen examen tipo test
INTERNA, SIN_TEST = {'benidorm', 'gata de gorgos', 'teulada', 'busot'}, {'gata de gorgos', 'teulada', 'atzubia l', 'vall de gallinera la', 'alfas del pi l', 'cocentaina'}
# El BOP solo publica el extracto: el temario procede de las bases íntegras que enlaza el ayuntamiento
BASES = {'pilar de la horadada': 'https://sede.pilardelahoradada.org/portal/gdConecta/CUD:16343026033152073126.pdf',
         'campello el': 'https://www.elcampello.es/upload/convocatorias_ficheros/20260813_publicacin_edictos_20260071_anuncio_312026_bases_especificas_3_plazas_de_auxiliar_administrativo_1.pdf',
         'denia': 'https://denia.convoca.online/processDetail.html?id=5a47b39f-41df-47f0-0b8a-08de3ece0205&type=0',
         'monover monovar': 'https://www.monovar.es/wp-content/uploads/2025/04/20250324_Otros_Bases-dos-plazas-Auxiliar-Administrativa-o-correctas.pdf',
         'alacant alicante': 'https://w3.alicante.es/rrhh/oposiciones/oposicion.php?anyo=2023&nconv=5&idconv=37',
         'elx elche': 'https://www.elche.es/wp-content/uploads/2024/02/BASES-5-AUXILIARES-A.G.-TURNO-LIBRE-RESERVA-DISCAPACIDAD-FISICA.SENSORIAL-2023.pdf',
         'rojales': 'https://rojales.sedelectronica.es/preview-document/bc225867-fb31-47a2-98b0-f15d100fd158/',
         'salinas': 'https://www.salinas.es/sites/default/files/2025-10/Bases%20Gestor%20Administrativo%20C2.pdf',
         'xixona jijona': 'https://www.xixona.es/wp-content/uploads/2023/08/EDICTO_BASES_AUXADMINISTRATIVO.pdf',
         'alfas del pi l': 'https://www.lalfas.es/wp-content/uploads/2022/11/BASES-Y-CONVOCATORIA-EMPLEO-TEMPORAL-AUXILIARES-ADMINISTRACION-GENERAL.pdf'}


def oficiales(nombre, mapa=None):
    ls = [l for l in (R/'data'/'temarios'/f'{nombre}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    if mapa is None:   # la correspondencia va en la tercera columna
        ls, mapa = [l.rsplit('|', 1)[0] for l in ls], [l.rsplit('|', 1)[1] for l in ls]
    assert len(ls) == len(mapa), (nombre, len(ls), len(mapa))
    out = []
    for l, m in zip(ls, mapa):
        num, txt = l.split('|', 1)
        out.append({'num': num, 'texto': txt, 'comunes': m.split()})
    return out


cfg = json.loads((R/'data'/'age'/'config.json').read_text(encoding='utf-8'))
age = [{'id': t['id'], 'num': ('Ps.' if t['bloque'] == 'psico' else 'II.' if t['bloque'] == 'b2' else 'I.') + str(t.get('num') or i), 'texto': t['nombre'], 'comunes': AGE[t['id']].split(), 'bloque': {'b1': 0, 'psico': 1, 'b2': 2}[t['bloque']]}
       for i, t in enumerate(cfg['temas'], 1)]
gva, crev, petrer, torrevieja = oficiales('gva', GVA), oficiales('crevillent', CREV), oficiales('petrer', PETRER), oficiales('torrevieja', TORREVIEJA)
petrer[13]['falta'] = 'Ley 1/2022, de Transparencia y Buen Gobierno de la Comunitat Valenciana'
petrer[15]['falta'] = 'I Plan de Igualdad del Ayuntamiento de Petrer'
for k, t in enumerate(gva):
    t['bloque'] = 0 if k < 10 else 1 if k < 18 else 2 if k < 20 else 3
# normas de la Generalitat que el BOE no publica consolidadas: la app avisa de que hay que estudiarlas en el DOGV
for k, norma in {15: 'Decreto 42/2019', 17: 'Ley de Presupuestos de la Generalitat vigente', 18: 'Decreto 54/2025', 19: 'Decreto 30/2025', 23: 'Orden 19/2013'}.items():
    gva[k]['falta'] = norma
gva[7]['falta'] = 'Ley 9/2003, de la Generalitat'
local = [{'num': str(i), 'texto': l.split('|')[0], 'comunes': l.split('|')[1].split(), 'bloque': 0} for i, l in enumerate(LOCAL.split('\n'), 1)]
for t in crev + petrer + torrevieja:
    t['bloque'] = 0
B = lambda n, k: {'nombre': n, 'n': k}
tem = {
 'age': {'oficial': True, 'nombre': 'Auxiliar Administrativo del Estado (C2)', 'fuente': {'txt': 'BOE-A-2025-26262, anexo I (títulos resumidos)', 'url': cfg['convocatoria']['url']},
         'examen': {'minutos': 90, 'penal': 1/3, 'bloques': [B('Bloque I · Organización pública', 30), B('Psicotécnicos', 30), B('Bloque II · Actividad administrativa y ofimática', 50)], 'nota': 'Ejercicio único con dos partes eliminatorias. Cada fallo resta un tercio de acierto.'}, 'temas': age},
 'gva': {'oficial': True, 'nombre': 'Auxiliar de la Generalitat (C2-01)', 'fuente': {'txt': 'DOGV núm. 10331, de 27.03.2026 (Orden 9/2026, convocatoria 70/26, anexo IV)', 'url': 'https://dogv.gva.es/datos/2026/03/27/pdf/2026_8071_es.pdf'}, 'fecha': '2026-03-27',
         'examen': {'minutos': 95, 'penal': 1/3, 'bloques': [B('Parte general', 30), B('Parte especial · Derecho, función pública y presupuesto', 45), B('Atención a la ciudadanía', 10), B('Informática y ofimática', 10)], 'nota': 'La duración la fija el tribunal: nunca menos de 60 segundos por pregunta. Se aprueba con el 50 % de respuestas netas.'}, 'temas': gva},
 'crevillent': {'oficial': True, 'nombre': 'Auxiliar Administrativo de Crevillent', 'fuente': {'txt': 'BOP de Alicante núm. 19, de 29/01/2025 (edicto 556)', 'url': 'https://crevillent.es/wp-content/uploads/2025/01/bop-publicacion-bases-29-01-25.pdf'}, 'fecha': '2025-01-29',
         'examen': {'minutos': 60, 'penal': 1/3, 'bloques': [B('Primer ejercicio · Test', 50)], 'nota': 'Es solo el primer ejercicio. El proceso incluye también ejercicio teórico-práctico, prueba situacional, valenciano y concurso.'}, 'temas': crev},
 'petrer': {'oficial': True, 'nombre': 'Auxiliar de Administración General de Petrer', 'fuente': {'txt': 'Bases específicas del Ayuntamiento de Petrer (6 plazas, OEP 2021 y 2022)', 'url': 'https://petrer.es/wp-content/uploads/2024/05/20240304_Otros_BASES-AAG-OEP-2021-Y-2022-TL-Y-TDF.pdf'}, 'fecha': '2024-03-08',
         'examen': {'minutos': 50, 'penal': 1/3, 'bloques': [B('Primer ejercicio · Test', 40)], 'nota': 'Es solo el primer ejercicio, sin las 5 preguntas de reserva. El segundo incluye supuestos prácticos y una prueba de competencias.'}, 'temas': petrer},
 'torrevieja': {'oficial': True, 'nombre': 'Auxiliar de Administración General de Torrevieja', 'fuente': {'txt': 'Bases del Ayuntamiento de Torrevieja (13 plazas libres y 3 reservadas; BOP de Alicante núm. 171, de 9/9/2026)', 'url': 'https://torrevieja.es/sites/default/files/repositorio-archivos/basestreceauxiliares.pdf'}, 'fecha': '2026-09-09',
         'examen': {'minutos': 90, 'penal': 1/3, 'bloques': [B('Primer ejercicio, parte I · Test', 50)], 'nota': 'Son los máximos de las bases para la parte I. Hay además preguntas cortas y supuestos prácticos. La promoción interna de 2026 tiene otro temario.'}, 'temas': torrevieja},
 'local': {'oficial': False, 'nombre': 'Temario local orientativo', 'fuente': {'txt': 'Elaboración propia a partir de los contenidos habituales en la Administración local. No es oficial.', 'url': None}, 'fecha': None,
         'examen': {'minutos': 60, 'penal': 1/3, 'bloques': [B('Test', 50)], 'nota': 'Formato supuesto (50 preguntas, 60 minutos, un tercio de penalización). Comprueba siempre las bases.'}, 'temas': local},
}
def anade(clave, archivo, nombre, bloques, minutos, penal, nota, fecha, fuente):
    ts, bs = oficiales(archivo), []
    nums = [t['num'] for t in ts]
    for i, b in enumerate(bloques.split(',')):
        k, _, r = b.partition(':')
        if r == 'todo':
            bs.append({'nombre': 'Todo el temario', 'n': int(k), 'todo': True})
            continue
        de, a = (nums.index(x) for x in r.split('-')) if r else (0, len(ts) - 1)
        for t in ts[de:a + 1]:
            t['bloque'] = i
        bs.append(B((f'Temas {r.replace("-", " a ")}' if r.split('-')[0] != r.split('-')[1] else f'Tema {r.split("-")[0]}') if r else 'Ejercicio único · Test' if nota.startswith('Ejercicio único') else 'Primer ejercicio · Test', int(k)))
    for t in ts:
        if not t['comunes']:
            t['falta'] = 'materia sin preguntas en la app'
    q, _, d = penal.partition('/')
    assert clave not in tem, clave
    tem[clave] = {'oficial': True, 'nombre': f'Auxiliar Administrativo de {nombre}'.replace(' de el ', ' del '), 'fuente': fuente, 'fecha': fecha,
                  'examen': {'minutos': int(minutos), 'penal': float(q) / float(d or 1), 'bloques': bs, 'nota': (('' if len(bs) > 1 or nota.startswith('Ejercicio único') else 'Es solo el primer ejercicio, sin las preguntas de reserva. ') + nota).strip()}, 'temas': ts}


dia = lambda f: '/'.join(str(int(x)) for x in f.split('-')[::-1])
for l in BOP.split('\n'):
    clave, archivo, nombre, bop, edicto, bloques, minutos, penal, nota = l.split('|')
    f, n = bop.split('_')
    anade(clave, archivo, nombre, bloques, minutos, penal, nota, f, {'txt': f'BOP de Alicante núm. {n}, de {dia(f)} (edicto {edicto})', 'url': f'https://www.dip-alicante.es/bop2/pdftotal/{f[:4]}/{f[5:7]}/{f[8:]}_{n}/bop.pdf'})
# Valencia y Castellón: data/bop_46.txt y data/bop_12.txt. Una línea por temario:
#   clave|archivo|nombre|fecha_número|anuncio|preguntas por bloque|minutos|penalización|marcas|nota|enlace a las bases, si no es el del BOP
#   marcas: i = solo promoción interna · r = el examen real no es tipo test · n = entidad que no sale en el BOE (la app la añade a la lista)
for cod, prov in (('46', 'Valencia'), ('12', 'Castellón')):
    for l in (R/'data'/f'bop_{cod}.txt').read_text(encoding='utf-8').splitlines():
        clave, archivo, nombre, bop, anuncio, bloques, minutos, penal, marcas, nota, *url = l.split('|')
        f, n = bop.split('_')
        txt = f'BOP de {prov} núm. {n}, de {dia(f)}' + (f' (anuncio {anuncio})' if anuncio else '')
        anade(clave, archivo, nombre, bloques, minutos, penal, nota, f, {'txt': txt + ', copia en la web municipal' if cod == '12' else 'Bases íntegras de la entidad. Extracto en el ' + txt, 'url': url[0]} if url else {'txt': txt, 'url': f'https://bop.dival.es/bop/downloads?anuncioNumReg={anuncio}&lang=es'})
        if 'i' in marcas:
            INTERNA.add(clave)
        if 'r' in marcas:
            SIN_TEST.add(clave)
        if 'n' in marcas:
            tem[clave]['entidad'], tem[clave]['prov'] = nombre, cod
# Universidades: data/universidades.txt, con las mismas columnas que bop_46.txt; en vez de «marcas» lleva «sigla provincia».
#   En los bloques, «todo» indica una prueba sobre el temario completo.  En FALTA_UNI, lo que la app no cubre de cada universidad.
FALTA_UNI = {
 'umh': {'I.4': 'cómo funcionan la sede electrónica, el registro y el catálogo de procedimientos de la UMH', 'II.9': 'la delegación de protección de datos de la UMH',
         'II.11': 'VI Plan Director de la UMH (2021-2025); aquí se explica el VII, que lo sustituye', 'II.20': 'Drive, Chat, Meet y Calendar'},
 'uv': {}}
for l in (R/'data'/'universidades.txt').read_text(encoding='utf-8').splitlines():
    clave, archivo, nombre, dogv, anuncio, bloques, minutos, penal, sigla, nota, url = l.split('|')
    f, n = dogv.split('_')
    sigla, prov = sigla.split()
    anade(clave, archivo, nombre, bloques, minutos, penal, nota, f, {'txt': f'DOGV núm. {n}, de {dia(f)} ({anuncio})', 'url': url})
    x = tem[clave]
    x.update(nombre=f'Auxiliar Administrativo (C2) de {nombre}', entidad=nombre.removeprefix('la '), prov=prov, uni=sigla)
    for t in x['temas']:
        if t['num'] in FALTA_UNI[sigla]:
            t['falta'] = FALTA_UNI[sigla][t['num']]
        assert t['comunes'] or t.get('falta', '').find('materia') < 0, (clave, t['num'])
for clave, url in BASES.items():
    f = tem[clave]['fuente']
    f['txt'], f['url'] = 'Bases íntegras del ayuntamiento. Extracto en el ' + f['txt'], url
for clave in INTERNA:
    tem[clave]['interna'] = True
for clave in SIN_TEST:
    e = tem[clave]['examen']
    e['bloques'][0]['nombre'], e['nota'] = 'Test de repaso', e['nota'].replace('Es solo el primer ejercicio, sin las preguntas de reserva. ', '')
tem['teulada']['temas'][14]['falta'] = 'Ley 9/2003, de la Generalitat'
usados = {c for o in tem.values() for t in o['temas'] for c in t['comunes']}
assert usados <= IDS, usados - IDS
assert IDS <= usados, IDS - usados
(R/'data'/'temas.json').write_text(json.dumps(temas, ensure_ascii=False, indent=1), encoding='utf-8')
(R/'data'/'temarios.json').write_text(json.dumps(tem, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(temas), 'temas comunes;', {k: len(v['temas']) for k, v in tem.items()})
