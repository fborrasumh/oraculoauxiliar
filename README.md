# OráculoAuxiliar

**https://fborrasumh.github.io/oraculoauxiliar/**

Web gratuita y sin cuentas para preparar a la vez varias oposiciones de **auxiliar administrativo**: Administración del Estado, Generalitat Valenciana y los 141 municipios de Alicante.

## Qué hace
- **Plan**: cruza los temarios elegidos y ordena los temas por su peso en el examen y por lo que ya dominas.
- **Temario**: el programa de cada oposición y el articulado vigente del BOE.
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
| Resto de municipios, Diputación y entidades | **Orientativo**, elaboración propia | — |

Las preguntas marcadas como «contrastadas» se redactaron con IA. El programa comprueba que la cita que las justifica figura literalmente en el texto vigente del BOE. **No las ha revisado una persona experta** y el control no detecta un enunciado mal planteado. Las oficiales son de los exámenes del Estado de 2022 a 2026 y proceden de [OráculoOposiciones](https://github.com/fborrasumh/oraculooposiciones).

## Cómo añadir el temario oficial de un municipio
1. Guarda el programa en `data/temarios/<nombre>.txt`, un tema por línea: `número|texto`.
2. En `scripts/define_temas.py`, añade la lista de temas comunes de cada uno (como `CREV`) y su entrada en `tem`, con fuente y formato del examen.
   El nombre de la entrada debe ser el del municipio en minúsculas y sin tildes: la app lo asigna sola.
3. Ejecuta los comandos de abajo. Si falta la correspondencia de algún tema, el script se detiene.

## Regenerar y probar
```bash
python3 scripts/define_temas.py      # temas y temarios
python3 scripts/verifica.py --refrescar   # contrasta el banco con el BOE
python3 scripts/textos.py            # articulado por tema
python3 scripts/convocatorias.py     # convocatorias nuevas del BOE
python3 build.py                     # monta index.html
node tests/test_nucleo.js && node tests/humo.js   # humo.js necesita Playwright
```
Las preguntas se editan en `data/banco_fuente.txt`: `tema|LEY:artículo|pregunta|correcta|incorrecta|incorrecta|incorrecta|cita literal`.

Licencia MIT para el código. Los textos legales proceden de la Agencia Estatal Boletín Oficial del Estado; solo tiene valor oficial lo publicado en el diario.
