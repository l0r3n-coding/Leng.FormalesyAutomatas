# Bitácora de Contratos e Interfaces (Handshake Log)

Proyecto: Compilador FI-Lang con PLY, TAC y Flet. Lenguajes Formales y Autómatas (0442), UNAM FI.

> Bitácora final de contratos, interfaces, integración y colaboración de las tres parejas del equipo.

## Hitos

| Hito | Entregable | Responsable | Evidencia en Git | Fecha y hora |
|---|---|---|---|---|
| H1 | `ast_nodes.py` (contrato del AST) | Pareja 1 | Commit `c85ddcc` (IrvingCarmona) | 29-nov-2026 11:56 |
| H3 | `parser.py` funcional, `parser.out` sin conflictos | Pareja 1 | Commit `c85ddcc` | 29-nov-2026 11:56 |
| H5 | Integración: parser + TAC + Flet; refinamiento de `p_error` y caso de anidamiento profundo | Pareja 1 | Commit `6c13d2c` (rama `feat/lexer-parser`) | 04-dic-2026 19:22 |
| H6 | Release `v1.0-entrega`, informe final y paquete de evidencias | Equipo | [Release v1.0-entrega](https://github.com/l0r3n-coding/Leng.FormalesyAutomatas/releases/tag/v1.0-entrega), commit `3ac8b06` | 06-dic-2026 |

Nota de transparencia: los commits reales abarcan del 29 de noviembre al 6 de diciembre de 2026, no una sola ventana de 6 horas. Se registran las fechas tal como aparecen en `git log`.

## Contratos acordados entre parejas

| Contrato | Detalle |
|---|---|
| Entrada del pipeline | `parse(codigo)` devuelve `ParseResult(ast, tokens, errors)` |
| `ast` | Nunca es `None`; con errores devuelve un AST parcial o `ProgramNode([])` |
| Bloques | `statements`, `then_body`, `else_body`, `body` son listas de nodos; `else_body` es `None` sin `else` |
| `LiteralNode.value` | Siempre `str` con el lexema |
| `VarNode` | Usa el atributo `name` (no `var_name`) |
| Recorrido genérico | Todo nodo tiene `lineno`, `children()` y `label()` |
| Errores | `CompileError(kind, message, line, column)`, con `kind` `'léxico'` o `'sintáctico'`, ordenados por línea y columna |

## Bloqueos y resoluciones

| # | Bloqueo | Parejas | Resolución |
|---|---|---|---|
| 1 | `VarNode` usa `name`; el generador TAC buscaba otro atributo y faltaba `visit_VarNode` | 1 y 2 | Se agregó `visit_VarNode` que retorna `node.name` en `tac_generator.py` |
| 2 | La interfaz necesita errores como lista, no solo salida en consola | 1 y 3 | `p_error` guarda `CompileError` en una lista; la interfaz los lee de `res.errors` |
| 3 | El generador TAC debe soportar ASTs parciales con errores | 1 y 2 | `parse()` nunca devuelve `None`; se probó el TAC sobre los 3 casos `p1_error_*.fi` sin excepciones |
| 4 | Recuperación de errores repetía o ocultaba errores | 1 | `p_stmt_error` llama a `errok()` para que el siguiente error sí se reporte |
| 5 | La interfaz Flet utilizaba una ruta incorrecta para importar el generador TAC. | Parejas 2 y 3 | Se corrigió la ruta a `Pareja-2_TAC_y_EXP` en `main.py`, permitiendo importar `TACGenerator`. La corrección quedó integrada mediante el PR #6. |

## Pruebas cruzadas de caja negra

| Programa | Diseñó | Tokens | Errores del parser | TAC sin colapsar (Pareja 2) | Captura de Flet (Pareja 3) |
|----------|--------|--------|--------------------|-----------------------------|----------------------------|
| `p1_error_1_sin_punto_coma.fi` | Pareja 1 | 47 | 1 (3:1) | Sí |Sí, AST parcial |
| `p1_error_2_parentesis_llaves.fi` | Pareja 1 | 35 | 3 (3:11, 5:1, 8:1) | Sí | Sí, AST parcial |
| `p1_error_3_caracter_y_anidado.fi` | Pareja 1 | 52 | 4 (léxico 3:11, 3:13, 4:11, 10:5) | Sí | Sí, AST parcial |

Evidencias de Flet: [03_capturas_flet](Pareja-3_Flet_AST/evidencias_ast/03_capturas_flet/)

## Pull Requests cruzados

| PR | Rama | Autor | Revisó | Estado |
|---|---|---|---|---|
| #2 | `feat/flet-visualizer` | Pareja 3 | Alexei140602 (Pareja 2), según registro del equipo; sin aprobación formal en GitHub | Fusionado el 04-dic-2026 |
| #3 | `feat/lexer-parser` | Pareja 1 | l0r3n-coding (Pareja 3), con comentario de revisión en el PR; sin aprobación formal en GitHub | Fusionado el 06-dic-2026 |
| #4 | `feat/ast-pruebas` | Pareja 3 | BolililloZenseido (Pareja 1), con aprobación formal en GitHub y comentario de revisión | Fusionado el 06-dic-2026 |
| #5 | `feat/tac-generator` | Pareja 2 | BolililloZenseido (Pareja 1), con aprobación formal en GitHub y comentario de revisión | Fusionado el 06-dic-2026 |
| #6 | `feat/ast-pruebas` | Pareja 3 (Natalinpro) | BolililloZenseido (Pareja 1), aprobación formal posterior a la fusión | Fusionado el 06-dic-2026, commit `715f76c` |
| #7 | `docs/cierre-h6` | l0r3n-coding (Pareja 3) | Alexei140602 (Pareja 2), comentario de revisión | Fusionado el 06-dic-2026, commit `e8f8092` |

## Cambios subidos directamente a `main` (sin Pull Request)

Se registran con transparencia para que la auditoría del historial coincida con esta bitácora.

| Autor | Pareja | Contenido | Fecha |
|---|---|---|---|
| Alexei140602 | 2 | Primera versión de `tac_generator.py` y `tac_exporter.py` | Antes del 06-dic-2026 (ver `git log`) |
| Alexei140602 | 2 | Actualización de la tabla de Pull Requests de esta bitácora | 06-dic-2026 |
| Alexei140602 | 2 | Batería de pruebas .fi y renombrado de archivos de prueba | 06-dic-2026 |
| Natalinpro | 3 | Interfaz Flet: zoom y tamaño de PNG, pestaña TAC, renombrado de archivos (6 commits) | 06-dic-2026 |
| Natalinpro | 3 | Eliminación del archivo innecesario `n` (commit `db79517`) | 06-dic-2026 |
| Pareja1 | 1 | Registro del PR #3 en la bitácora (commit `43cfa0d`) | 06-dic-2026 |
| Pareja1 | 1 | Corrección de PR, aprobaciones y cambios directos (commit `6c3979f`) | 06-dic-2026 |

La rama `feat/ast-pruebas` quedó integrada en `main` mediante el PR #6, incluyendo la corrección de la ruta del generador TAC, la resolución de conflictos y las evidencias adicionales. La revisión cruzada fue realizada por BolililloZenseido, de la Pareja 1, después de la fusión.

## H6 — Cierre y entrega final del proyecto

Se concluyó la integración de los módulos desarrollados por las tres parejas, así como las pruebas individuales y cruzadas del compilador FI-Lang.

### Evidencias de entrega

- [x] Integración de los módulos en la rama `main`.
- [x] Pruebas individuales y cruzadas.
- [x] Evidencias gráficas del AST, TAC e interfaz Flet.
- [x] Registro de Pull Requests y revisiones cruzadas.
- [x] Elaboración y publicación del informe final.
- [x] Actualización del historial de Git en `evidencias/git_log.txt`.
- [x] Creación del tag `v1.0-entrega`.
- [x] Publicación de la release final.

### Versión final

- Tag: `v1.0-entrega`
- Commit: `3ac8b06`
- [Release final del proyecto](https://github.com/l0r3n-coding/Leng.FormalesyAutomatas/releases/tag/v1.0-entrega)

Con la publicación de la release, el informe final y el paquete de evidencias, se da por concluido el hito H6 y la entrega final del proyecto.
