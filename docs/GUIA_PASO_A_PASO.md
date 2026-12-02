# Guía paso a paso: preguntarle a Genie One sobre la formación de colaboradores

Esta guía acompaña el taller práctico de unas cuatro horas. Ustedes trabajan en su propio **Databricks Free Edition**, con cuatro tablas de formación de colaboradores que crea el notebook `notebooks/01_inicializar_datos`. Los datos son sintéticos.

| Paso | Qué hacen ustedes | Tiempo |
|---|---|---|
| 0 | Preparar el workspace y crear las tablas | 15 min |
| 1 | Encontrar las tablas y leer sus comentarios | 10 min |
| 2 | Cinco preguntas para arrancar | 30 min |
| 3 | Sus propias preguntas | 25 min |
| 4 | Validar una respuesta | 15 min |
| 5 | Memoria | 15 min |
| 6 | Skills | 25 min |
| 7 | Tareas recurrentes | 10 min |
| 8 | Un tablero con Genie Code, en tres pasos | 20 min |
| 9 | Datos sensibles y siguientes pasos | 10 min |

Todos los textos entre comillas se copian tal cual en Genie One. Los números que aparecen como "esperado" salen del notebook, que es determinista: si ejecutan lo mismo, ven lo mismo.

---

## Paso 0. Preparar el workspace (15 min)

1. **Creen su Free Edition** en [databricks.com/learn/free-edition](https://www.databricks.com/learn/free-edition) con un correo personal de **Gmail** (no uno de Microsoft). Si ya tienen una cuenta, usen esa.
2. **Clonen el repositorio.** En el menú lateral, **Workspace > Create > Git folder**, con la URL `https://github.com/scaravacap/genie-one-talento-humano-workshop`. Es público, no pide credenciales.
3. **Abran** `notebooks/01_inicializar_datos` dentro del Git folder.
4. **Conecten el cómputo Serverless** (arriba a la derecha, es el único que ofrece Free Edition) y pulsen **Run all**. Tarda entre 1 y 2 minutos.
5. **Verifiquen.** La última celda del notebook imprime cuatro líneas `OK`. Si alguna dice `ERROR`, vuelvan a ejecutar el notebook completo: es seguro repetirlo, reemplaza las tablas.

Al terminar tienen el catálogo `taller_genie`, esquema `talento_humano`, con estas cuatro tablas:

| Tabla | Filas | Columnas |
|---|---|---|
| `ao_asistencias_formaciones` | 16.000 | 11 |
| `ao_catalogo_formaciones` | 150 | 20 |
| `ao_categoria` | 10 | 2 |
| `ao_subtema` | 38 | 2 |

Si prefieren otro nombre de catálogo o de esquema, cámbienlo en los widgets en la parte superior del notebook y úsenlo en el resto de la guía.

## Paso 1. Encontrar las tablas (10 min)

Antes de preguntar, miren qué hay.

1. En el menú lateral abran **Catalog** y naveguen a `taller_genie` > `talento_humano`. Si su menú de Genie ofrece **Discover**, también les sirve para llegar a las mismas tablas.
2. Abran `ao_catalogo_formaciones` y revisen la pestaña **Columns**. Cada columna tiene un comentario en español.
3. Lean estos tres comentarios, porque Genie los usa para interpretar los datos:
   - `Duracion_Total`: la duración viene como **texto con coma decimal** (por ejemplo `2,00`).
   - `Id_Subtema`: `-2` significa que la formación no tiene subtema.
   - `Fecha_Inicio`: `1969-12-31 19:00` significa fecha no informada.
4. Abran `ao_asistencias_formaciones` y fíjense en `Avance_Curso` (es un estado, no un porcentaje) y en `Aprobacion_Curso`.

**Ejercicio 1.** Elijan dos columnas que les parezcan útiles para un informe de formación y anótenlas. Las comparamos entre todos.

Las tablas se relacionan así:

```
ao_asistencias_formaciones --Id_Formacion--> ao_catalogo_formaciones --Id_Categoria--> ao_categoria
                                                                      --Id_Subtema----> ao_subtema
```

El catálogo también trae `Id_Cluster` e `Id_Eje_Tematico`, que no tienen una tabla con su nombre: Genie los muestra como códigos.

## Paso 2. Cinco preguntas para arrancar (30 min)

Abran **Genie One** (el chat de Genie, en el menú lateral). Copien cada pregunta, lean la respuesta y lean también la sección donde Genie explica cómo contó. Una tabla por vez y después cruces.

Si Genie no encuentra el esquema, agreguen al final de la pregunta: *"Usa las tablas de taller_genie.talento_humano"*.

| # | Pregunta | Tablas | Qué miren |
|---|---|---|---|
| 1 | ¿Cuántas matrículas hay por estado y qué porcentaje de las finalizadas fueron aprobadas? | asistencias | Sobre qué base calculó el porcentaje. Esperado: 14.881 activas, 1.119 canceladas y 81,7% de aprobación sobre 10.312 finalizadas |
| 2 | ¿Cuántas formaciones hay por categoría y por modalidad? Muéstrame una tabla. | catálogo y categoría | Cinco formaciones aparecen en "Sin Información" |
| 3 | ¿Cuáles son las 10 formaciones con más matrículas y cuál es el porcentaje de aprobación de cada una? | asistencias y catálogo | Si el porcentaje se calculó sobre todas las matrículas o solo sobre las finalizadas |
| 4 | ¿Cuál es el porcentaje de aprobación por modalidad? ¿Las formaciones virtuales aprueban menos que las presenciales? | asistencias y catálogo | Esperado: presencial 91,0%, híbrido 85,2%, virtual 77,4% |
| 5 | ¿Cuántas horas totales de formación completaron los colaboradores que aprobaron, por categoría? | asistencias, catálogo y categoría | Cómo convirtió la duración de texto a número. Esperado: 42.364,5 horas en total si incluyen "Sin Información" |

## Paso 3. Sus propias preguntas (25 min)

Esta es la parte donde más se aprende.

1. **Pregunten.** Escriban su pregunta con contexto, criterio y formato. No necesitan indicar la tabla.
2. **Revisen.** Lean cómo contó Genie: qué tablas y filtros usó, y si la definición es la que ustedes tenían en mente.
3. **Iteren.** Ajusten hasta que sirva.
4. **Compartan.** Cuéntenle al grupo qué funcionó y qué falló.

Cuatro técnicas que funcionan con cualquier pregunta:

| Técnica | Cómo se ve |
|---|---|
| Estructuren la pregunta en partes: qué quieren saber, a quiénes aplica y cómo lo quieren ver | "Quiero el porcentaje de aprobación, de las formaciones virtuales de 2026, en una tabla por categoría" |
| Iteren en vez de buscar la pregunta perfecta | "Ahora solo 2026", "Agrega el porcentaje del total", "Muéstralo en barras" |
| Corrijan con la respuesta misma | "Eso cuenta matrículas. Quiero colaboradores, cada uno una sola vez." |
| Pídanle que explique cómo contó | "¿Qué tablas y filtros usaste? ¿Qué cambia si cuento también las matrículas canceladas?" |

Una pregunta vaga y una específica, para comparar:

- Vaga: *"Dame las formaciones"*. Genie devuelve el catálogo completo, sin criterio.
- Específica: *"¿Cuántas matrículas de formaciones virtuales se finalizaron en 2026 y cuántas se aprobaron? Dame el porcentaje por categoría en una tabla."*

Si no tienen una pregunta a la mano, prueben una de estas:

- ¿Cuántos colaboradores tienen alguna formación sin iniciar desde hace más de tres meses?
- ¿Qué subtemas crecieron más en matrículas en 2026 frente a 2025?
- ¿Qué porcentaje de matrículas se canceló en Encuentros VA frente a Modulos VA?
- ¿Qué tipo de matrícula (manual, self o cohort) tiene mayor aprobación entre las finalizadas?
- ¿Cuántas formaciones no tienen subtema ni categoría asignada, y cuántas no tienen fecha de inicio informada?

## Paso 4. Validar una respuesta (15 min)

Una respuesta rápida puede ser incorrecta. Antes de usar un número:

- **Lean "cómo se contó":** tablas, filtros y definiciones.
- **Revisen filas contra colaboradores:** ¿cuenta personas o matrículas?
- **Revisen los valores especiales:** `-1`, `-2` y `Sin Clasificar` no son categorías reales. ¿Entraron en el conteo?
- **Contrasten** con una cifra que ya conozcan.

**Ejercicio 2.** Hagan esta pregunta:

> ¿Cuántos colaboradores no aprobaron alguna formación?

En una de nuestras pruebas Genie respondió **1.042**. La cifra correcta es **1.380**. Encuentren la diferencia:

1. Pídanle a Genie: *"¿Qué valores distintos tiene Aprobacion_Curso y cuántas matrículas tiene cada uno?"*
2. Fíjense en que `No Aprobado` y `No aprobado` son el mismo resultado escrito de dos formas.
3. Corrijan con la respuesta misma: *"Cuenta las dos escrituras de No aprobado como el mismo valor."*
4. Comparen con **1.380**.

Qué pasó: Genie filtró por una sola escritura y dejó fuera a 338 colaboradores. Las formas en que un dato real llega sucio se encuentran así, leyendo cómo se contó.

## Paso 5. Memoria (15 min)

Genie One puede guardar datos que ustedes le piden recordar y usarlos en conversaciones futuras. Las memorias son privadas, de cada persona.

Díganselo en el chat:

> Recuerda que cuando digo "formación completada" me refiero a matrículas Activas con avance Finalizado y aprobación "Aprobado", y que "No Aprobado" y "No aprobado" significan lo mismo.

Cada respuesta cita la memoria que usó. Con pulgar arriba o abajo le dicen si les sirvió, y si una memoria quedó vieja piden actualizarla o borrarla en el mismo chat.

**Ejercicio 3.** Definan dos memorias: una para un término de su equipo y otra para su forma preferida de ver los resultados. Después repitan la pregunta del ejercicio 2 sin explicar nada y comparen la respuesta.

## Paso 6. Skills (25 min)

Una skill es un conjunto de instrucciones, escritas en lenguaje natural, para una tarea que ustedes repiten. Genie la carga cuando su pedido la necesita, o ustedes la invocan escribiendo `/` y su nombre.

Pídanle a Genie que la cree:

> Crea una skill llamada informe-formación. Cuando te pida un periodo, cuenta matrículas por estado y avance, el porcentaje de aprobación sobre las finalizadas y las horas completadas (conviértelas de texto a número), desglosa por categoría y modalidad, y entrega una tabla lista para copiar.

Pruébenla con `/informe-formación` y un periodo, por ejemplo "primer semestre de 2026". Se edita con Genie, en lenguaje natural.

**Ejercicio 4.** En grupos de dos, elijan una tarea que repiten cada semana, conviértanla en skill, pruébenla con `/` y ajústenla hasta que el resultado sea el que usarían en su trabajo.

## Paso 7. Tareas recurrentes (10 min)

Una tarea programada ejecuta una pregunta a la hora que ustedes definan y publica el resultado en un chat.

1. **Descríbanla:**
   > Todos los lunes a las 8:00 envíame cuántas matrículas se finalizaron la semana anterior y su porcentaje de aprobación, por categoría.
2. **Confirmen.** Genie puede preguntarles la hora o la zona horaria y crea la tarea. También pueden crearla a mano, con título, instrucciones y horario.
3. **Pruébenla** con **Run now**, sin esperar al lunes. Cada corrida queda en un chat que pueden abrir.

**Ejercicio 5.** Creen una tarea que use la skill del ejercicio anterior, ejecútenla con Run now y revisen el resultado.

## Paso 8. Un tablero con Genie Code, en tres pasos (20 min)

Genie Code crea tableros AI/BI sobre las tablas del catálogo. Aplicamos el mismo principio de la mañana: un pedido corto por vez, revisamos el resultado y el siguiente pedido se apoya en el anterior. Los tres mensajes van en el mismo chat de Genie Code.

**Paso 1. La base.**

> Crea un tablero para hacer análisis de la formación de los colaboradores

Genie Code elige los indicadores, los filtros y las gráficas. Revisen que los totales coincidan con lo que validaron en el paso 2 (16.000 matrículas y 2.788 colaboradores distintos) y cómo definió cada tasa, porque es una decisión de negocio.

**Paso 2. Una pestaña de evolución.**

> Agrega la evolución mensual de las matrículas por categoría en otra pestaña

La primera pestaña debe quedar igual.

**Paso 3. La marca.**

> Aplica el branding de mi empresa usando estos colores: azul oscuro #001E60 y aqua #05C3DE

Cambian colores, tipografía y títulos. Las métricas no cambian: verifiquen comparando los indicadores contra el paso 2.

**Si Genie Code tarda o no está disponible en su cuenta**, el repositorio trae el resultado del paso 2 en `dashboards/tablero_formacion_colaboradores.lvdash.json`. Ábranlo desde el Git folder y confirmen que usa el warehouse Serverless Starter Warehouse.

## Paso 9. Datos sensibles y siguientes pasos (10 min)

Genie One no abre datos nuevos: respeta los permisos de Unity Catalog de cada usuario. Si ustedes tienen acceso a una columna, Genie también responde sobre ella.

| Datos que hay que tratar con cuidado | Enfoque para Talento Humano |
|---|---|
| Documento y correo de cada colaborador, y el nombre de la persona responsable de cada formación | Participación y finalización por categoría y modalidad |
| Calificación y aprobación por persona: es un resultado individual | Aprobación y horas de formación |
| Listas que permiten señalar a una persona, por ejemplo quién no aprobó una formación | Oferta del catálogo: plataformas, niveles y certificaciones |

Si el equipo no necesita el documento y el correo, se ocultan con una vista o con una máscara de columna en Unity Catalog, y Genie la respeta de inmediato.

**Esta semana:**

- Usen Genie One con una pregunta real de su trabajo cada día.
- Guarden como skill la que más repitan.
- Anoten lo que no funcionó, para ajustar comentarios y definiciones.

---

## Referencia: valores de las tablas

| Columna | Valores |
|---|---|
| `Tipo_Matricula` | `manual` (la inscribe un administrador), `self` (autoinscripción), `cohort` (por cohorte o grupo) |
| `Estado_Matricula` | `Activa`, `Cancelada` |
| `Avance_Curso` | `Sin iniciar`, `En curso`, `Finalizado` |
| `Aprobacion_Curso` | `Aprobado`, `No Aprobado`, `No aprobado`; nulo mientras el curso no termina |
| `Calificacion` | Número de 0 a 5 como texto |
| `Modalidad` | `Virtual`, `Presencial`, `Híbrido`, `Sin Clasificar` |
| `Tipo` | `Formativo`, `Informativo`, `Acompañamiento equipo`, `Acompañamiento grupal`, `Acompañamiento individual`, `Sin Clasificar` |
| `Fuente_Plataforma` | `Encuentros VA`, `Modulos VA` |
| `Nivel_Dominio` | `Conoce`, `Aplica`, `Desarrolla`, `En desarrollo`, `No aplica`, `Sin Clasificar` |
| `Id_Categoria` | Numérico para Encuentros VA, `CMOD01` a `CMOD04` para Modulos VA, `-1` sin información |
| `Id_Subtema` | `-1` sin información, `-2` no aplica |
| `Id_Certificacion_SF` | `-1` sin certificación |
| `Fecha_Inicio` y `Fecha_Fin` del catálogo | `1969-12-31 19:00` significa fecha no informada |

## Limpieza

Para borrar todo lo que creó el taller, ejecuten en un notebook o en el editor de SQL:

```sql
DROP CATALOG IF EXISTS taller_genie CASCADE;
```

Después borren el Git folder desde el menú **Workspace**.
