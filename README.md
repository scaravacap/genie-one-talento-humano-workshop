# Taller de Genie One: formación de colaboradores

Un taller práctico, de unas cuatro horas, para hacerle preguntas en lenguaje natural a las tablas de formación de un equipo de Talento Humano, con Genie One. Todo corre en **Databricks Free Edition**, con datos 100% sintéticos.

Ustedes clonan este repositorio, ejecutan un notebook que crea cuatro tablas y siguen la guía paso a paso.

| Qué hacen ustedes | Herramienta |
|---|---|
| Hacer preguntas sobre las cuatro tablas y validar las respuestas | Genie One |
| Enseñarle a Genie cómo habla su equipo | Memoria y skills de Genie One |
| Recibir un resumen sin pedirlo | Tareas recurrentes de Genie One |
| Construir un tablero en tres mensajes | Genie Code y AI/BI dashboards |

## Antes de empezar

1. Una cuenta de [Databricks Free Edition](https://www.databricks.com/learn/free-edition) (gratis), creada con un correo personal de Gmail y no uno de Microsoft.
2. Un Git folder con este repositorio: **Workspace > Create > Git folder**, URL `https://github.com/scaravacap/genie-one-talento-humano-workshop`.
3. Cómputo **Serverless** en el notebook. Es el único que ofrece Free Edition.
4. Ejecuten `notebooks/01_inicializar_datos` y esperen 1 a 2 minutos. Crea el catálogo `taller_genie`, el esquema `talento_humano` y las cuatro tablas.
5. Sigan la guía: [`docs/GUIA_PASO_A_PASO.md`](docs/GUIA_PASO_A_PASO.md).

## Las cuatro tablas

Todas con comentarios de columna en español. Genie los lee para interpretar los valores.

| Tabla | Filas | Columnas | Qué es |
|---|---|---|---|
| `ao_asistencias_formaciones` | 16.000 | 11 | Una fila por matrícula de un colaborador en una formación |
| `ao_catalogo_formaciones` | 150 | 20 | Una fila por formación: modalidad, tipo, plataforma, duración, nivel, responsable, certificación y fechas |
| `ao_categoria` | 10 | 2 | Categorías en las que se agrupan las formaciones |
| `ao_subtema` | 38 | 2 | Subtemas de cada categoría |

Llaves: asistencias a catálogo por `Id_Formacion`; catálogo a categoría por `Id_Categoria`; catálogo a subtema por `Id_Subtema`.

### Particularidades sembradas

Las tablas traen a propósito lo que suele traer un dato real, para que Genie y ustedes lo encuentren:

| Particularidad | Dónde |
|---|---|
| Duraciones como texto con coma decimal (`2,00`) | `Duracion`, `Duracion_otros_recursos`, `Duracion_Total` |
| Códigos especiales `-1` y `-2` | `Id_Categoria`, `Id_Subtema`, `Id_Certificacion_SF` |
| Fecha no informada como `1969-12-31 19:00` (el cero de Unix en hora de Colombia) | `Fecha_Inicio` y `Fecha_Fin` del catálogo: 54 de 150 formaciones |
| El mismo resultado escrito de dos formas, `No Aprobado` y `No aprobado` | `Aprobacion_Curso` |
| `Avance_Curso` como estado y no como porcentaje | `Sin iniciar`, `En curso`, `Finalizado` |
| Valores `Sin Clasificar` y columnas casi vacías | `Modalidad`, `Tipo`, `Nivel_Dominio`, `Publico_Priorizado` (nulo en 89 formaciones) |

### Cifras de referencia

Los datos son deterministas. Estas son las cifras que debe dar cada pregunta, para contrastar la respuesta de Genie:

| Qué | Valor |
|---|---|
| Matrículas, activas y canceladas | 16.000, 14.881 y 1.119 |
| Colaboradores distintos | 2.788 |
| Matrículas finalizadas y porcentaje de aprobación sobre ellas | 10.312 y 81,7% |
| Aprobación por modalidad (sobre matrículas con resultado) | Presencial 91,0%, Híbrido 85,2%, Virtual 77,4%, Sin Clasificar 81,9% |
| Matrículas por tipo | self 5.801, cohort 5.724, manual 4.475 |
| Colaboradores con alguna matrícula no aprobada | 1.380 (contando `No Aprobado` y `No aprobado`) |
| Formaciones sin categoría, sin subtema y con certificación | 5, 13 y 29 |
| Matrículas de Inteligencia artificial en 2025 y 2026 | 385 y 1.073 |

## Qué tiene el dato para que los ejemplos tengan historia

- La aprobación depende de la modalidad: presencial más alta, virtual más baja. Baja 10 puntos en Idiomas.
- Las formaciones de Inteligencia artificial nacen en septiembre de 2025, así que en 2026 crecen mucho frente a 2025.
- Las matrículas `manual` se concentran en Conocimiento regulatorio.
- Las matrículas de los últimos meses siguen sin iniciar o en curso, por eso las finalizaciones de octubre y noviembre de 2026 bajan.

## Qué cambia en Free Edition

| Límite | Efecto | Qué hace el taller |
|---|---|---|
| Solo cómputo serverless | No hay clusters clásicos | El notebook corre en serverless |
| Un solo SQL warehouse | Todas las consultas de Genie comparten el Serverless Starter Warehouse | Con 15 personas, cada una en su propio workspace, no se nota |
| Cuota diaria de cómputo | Si se agota, el cómputo se detiene hasta el día siguiente | Cada notebook y cada consulta del taller son pequeños |

## Notas para quien facilita el taller

- **Probado en un Free Edition limpio:** el notebook corre completo en 76 segundos y las verificaciones pasan; las preguntas de los pasos 2, 3 y 4 de la guía devuelven respuestas coherentes con la tabla de cifras (se probaron mediante el CLI de Databricks, que usa el mismo servicio que el chat de Genie One); el tablero de `dashboards/` se crea desde la API y su consulta devuelve 16.000 matrículas.
- **No probado:** memoria, skills y tareas recurrentes de Genie One, Genie Code y la apertura del tablero desde el Git folder, porque dependen de la interfaz web. Pruébenlos un día antes con una cuenta Free Edition nueva.
- **Genie no siempre responde igual.** El ejercicio del paso 4 (1.042 frente a 1.380) salió así en nuestras pruebas. Si en la sesión Genie cuenta bien las dos escrituras, el ejercicio sigue sirviendo: pidan que muestre los valores distintos de `Aprobacion_Curso`.
- **Cada persona crea su propio workspace.** Las tablas no se comparten entre participantes. Pidan un correo personal de Gmail a quien no tenga cuenta con anticipación.
- **Todo es sintético.** Ningún documento, correo ni persona es real. Los nombres de responsables son inventados.

## Estructura del repositorio

```
notebooks/01_inicializar_datos.py   Crea el catálogo, el esquema y las cuatro tablas con sus comentarios
docs/GUIA_PASO_A_PASO.md            La guía de la práctica, con las preguntas para copiar
dashboards/                         El tablero del paso 2 de Genie Code, como plan B
```

## Estado del material

Material de habilitación. Las funciones de Genie One y Genie Code cambian con frecuencia: verifiquen en la interfaz el nombre de cada opción antes de la sesión.
