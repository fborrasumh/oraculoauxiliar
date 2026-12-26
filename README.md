# OráculoAuxiliar

**https://fborrasumh.github.io/oraculoauxiliar/**

Web gratuita y sin cuentas para preparar a la vez varias oposiciones de **auxiliar administrativo**: Administración del Estado, Generalitat Valenciana, los 542 municipios de Alicante, Castellón y Valencia, y las universidades públicas de la Comunitat Valenciana.

## Qué hace
- **Plan**: cruza los temarios elegidos y ordena los temas por su peso en el examen y por lo que ya dominas.
- **Temario**: el programa de cada oposición y el articulado vigente del BOE, además de las normas propias de las universidades.
- **Entiende el tema**: presentación con un caso, esquemas y trampas de examen, y vídeo con subtítulos. En los 64 temas (guiones en `data/explica/`). Los temas sin ley de referencia son de elaboración propia.
- **Pódcast**: cada tema, conversado entre dos voces para escucharlo en el coche. En la ficha del tema, en `podcast.html` y por RSS (guiones en `data/podcast/`).
- **Practicar**: preguntas con su artículo y repaso de fallos a los 1, 3, 7, 21 y 60 días.
- **Simulacro**: número de preguntas, tiempo y penalización de cada convocatoria.
- **Preguntas con IA**: opcional, con la clave del estudiante, que no sale de su navegador salvo hacia el proveedor elegido.

## Qué es oficial y qué no
| | Temario | Fuente |
|---|---|---|
| Estado | Oficial (títulos resumidos) | BOE-A-2025-26262 |
| Generalitat, C2-01 | Oficial | DOGV 10331, de 27.03.2026 |
| Crevillent | Oficial | BOP de Alicante 19, de 29/01/2025 |
| Petrer (6 plazas, 2024) | Oficial | [Bases municipales](https://petrer.es/wp-content/uploads/2024/05/20240304_Otros_BASES-AAG-OEP-2021-Y-2022-TL-Y-TDF.pdf) |
| Torrevieja (13 + 3 plazas, 2026) | Oficial | [Bases municipales](https://torrevieja.es/sites/default/files/repositorio-archivos/basestreceauxiliares.pdf) |
| Diputación, Consorcio de Bomberos y otros 56 municipios | Oficial (en Benidorm, Busot, Gata de Gorgos y Teulada, solo promoción interna) | BOP de Alicante (en Alicante, Dénia, El Campello, Elche, l'Alfàs del Pi, Monòver, Pilar de la Horadada, Rojales, Salinas y Xixona, bases del ayuntamiento); número, fecha y edicto en la tabla `BOP` de `scripts/define_temas.py` |
| Valencia: 87 municipios y 7 entidades | Oficial (en Cheste, Cullera, Meliana y Paterna, solo promoción interna) | BOP de Valencia; número, fecha y anuncio en `data/bop_46.txt` |
| Castellón: 16 municipios | Oficial | BOP de Castellón, con la copia de las webs y sedes municipales; número, fecha y enlace en `data/bop_12.txt` |
| Universidad Miguel Hernández (19 y 12 plazas, 2025) y Universitat de València (54 plazas, 2024) | Oficial | DOGV; número, fecha y enlace en `data/universidades.txt`. La normativa propia (estatutos, presupuesto, convenios…) está en `data/normas/`; lo que falta se avisa en cada tema |
| Resto de municipios y entidades | **Orientativo**, elaboración propia | — |

Los temarios del BOP se extrajeron de los PDF con un programa. La correspondencia con los temas de la app se hizo con reglas y ajustes a mano, no la ha revisado una persona experta.

Las preguntas marcadas como «contrastadas» se redactaron con IA. El programa comprueba que la cita que las justifica figura literalmente en el texto vigente del BOE o, en las normas propias de las universidades, en el documento oficial que publica cada una. **No las ha revisado una persona experta** y el control no detecta un enunciado mal planteado. Las oficiales son de los exámenes del Estado de 2022 a 2026 y proceden de [OráculoOposiciones](https://github.com/fborrasumh/oraculooposiciones).

## Cómo añadir el temario oficial de un municipio
1. Guarda el programa en `data/temarios/<archivo>.txt`, un tema por línea: `número|texto|temas comunes`. Si la app no cubre la materia, deja vacía la tercera columna.
2. Añade una línea a la tabla `BOP` de `scripts/define_temas.py`, con el boletín y el formato del examen. Para Valencia o Castellón, añade la línea a `data/bop_46.txt` o `data/bop_12.txt`, y para una universidad, a `data/universidades.txt`; las columnas están explicadas en ese mismo script.
   La clave es el nombre del municipio en minúsculas y sin tildes: la app lo asigna sola.
3. Ejecuta los comandos de abajo. Si aparece un tema común desconocido, el script se detiene.

## Normas que no están en el BOE
Las normas propias de la Universidad Miguel Hernández y de la Universitat de València, y el decreto valenciano de precios públicos, no tienen una versión en datos abiertos. Sus artículos se copiaron de los documentos oficiales a `data/normas/<clave>.json` con un programa, y se limpiaron a mano los pies de página y las tablas. Solo están los artículos que usa la app. El reglamento de presupuesto de la Universitat de València está en valenciano, como el original que se consultó.

- `data/leyes.json` guarda de cada norma el enlace al documento oficial, la edición y la fecha.
- `python3 scripts/fuentes.py` descarga esos documentos cada lunes y compara su huella con la guardada en `data/normas_huellas.json`. Si alguno cambia, **solo avisa**: hay que revisar el texto a mano, actualizar `data/normas/` y ejecutar `python3 scripts/fuentes.py --guarda`.
- Las bases de presupuesto cambian cada año, con enlaces nuevos: el aviso no detecta una edición publicada en otra dirección.

## Cómo añadir la explicación de un tema
1. Escribe el guion en `data/explica/<tema>.json`. Sirve de modelo `lpac-procedimiento.json`.
2. Ejecuta `python3 build.py`: crea `presentaciones/<tema>.html` y comprueba que cada cita figura en el texto de la norma.
3. Súbelo a `main`. El flujo «Explicaciones» fabrica el vídeo, y la web lo muestra al terminar.

Ese flujo se activa además cada lunes. Si ha cambiado un artículo citado, pone un aviso en la presentación, retira el vídeo y abre una incidencia. **No reescribe los guiones**: los redacta una IA y no los ha revisado una persona experta.

## Regenerar y probar
```bash
python3 scripts/define_temas.py      # temas y temarios
python3 scripts/verifica.py --refrescar   # contrasta el banco con el BOE
python3 scripts/textos.py            # articulado por tema
python3 scripts/convocatorias.py     # convocatorias nuevas del BOE
python3 scripts/fuentes.py           # avisa si cambia un documento de las universidades
python3 build.py                     # monta index.html
node tests/test_nucleo.js && node tests/humo.js   # humo.js necesita Playwright
```
Las preguntas se editan en `data/banco_fuente.txt`: `tema|LEY:artículo|pregunta|correcta|incorrecta|incorrecta|incorrecta|cita literal`.

Licencia MIT para el código. Los textos legales proceden de la Agencia Estatal Boletín Oficial del Estado; los de las universidades, de los documentos que publica cada una, y el Decreto 101/2024, del Diari Oficial de la Generalitat Valenciana. Solo tiene valor oficial lo publicado en el diario correspondiente.
