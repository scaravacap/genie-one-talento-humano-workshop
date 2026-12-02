# Databricks notebook source
# MAGIC %md
# MAGIC # 01. Inicializar los datos del taller: formación de colaboradores
# MAGIC
# MAGIC Este notebook crea, en el workspace de ustedes, las cuatro tablas sobre las que van a hacerle preguntas a Genie One:
# MAGIC
# MAGIC | Tabla | Filas | Qué contiene |
# MAGIC |---|---|---|
# MAGIC | `ao_asistencias_formaciones` | 16.000 | Una fila por matrícula de un colaborador en una formación (11 columnas) |
# MAGIC | `ao_catalogo_formaciones` | 150 | Una fila por formación: modalidad, tipo, duración, nivel, responsable y fechas (20 columnas) |
# MAGIC | `ao_categoria` | 10 | Categorías en las que se agrupan las formaciones (2 columnas) |
# MAGIC | `ao_subtema` | 38 | Subtemas de cada categoría (2 columnas) |
# MAGIC
# MAGIC Los datos son **100% sintéticos y deterministas**: si dos personas ejecutan el notebook, obtienen exactamente los mismos números. Ninguna persona, documento ni correo es real.
# MAGIC
# MAGIC Cada columna lleva un **comentario** de Unity Catalog. Genie los lee para entender qué significa cada valor, por ejemplo que `-1` es "sin información" o que la duración viene como texto con coma decimal. Por eso este notebook los crea junto con las tablas.
# MAGIC
# MAGIC **Cómputo:** serverless. **Tiempo:** 1 a 2 minutos.

# COMMAND ----------

dbutils.widgets.text("catalogo", "taller_genie", "Catálogo")
dbutils.widgets.text("esquema", "talento_humano", "Esquema")

CAT = dbutils.widgets.get("catalogo")
SCH = dbutils.widgets.get("esquema")
FQ = f"{CAT}.{SCH}"
print("Destino:", FQ)


def u(col, k):
    """Número pseudoaleatorio determinista en [0, 1) a partir de una columna y una semilla."""
    return f"(pmod(hash({col}, {k}), 1000000) / 1000000.0)"

# COMMAND ----------

# MAGIC %md ## 1. Catálogo y esquema

# COMMAND ----------

spark.sql(f"""CREATE CATALOG IF NOT EXISTS {CAT}
              COMMENT 'Taller de Genie One. Datos 100% sintéticos'""")
spark.sql(f"""CREATE SCHEMA IF NOT EXISTS {FQ}
              COMMENT 'Formación de colaboradores de Talento Humano: asistencias, catálogo, categorías y subtemas. Sintético'""")
spark.sql(f"USE CATALOG {CAT}")
spark.sql(f"USE SCHEMA {SCH}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Categorías
# MAGIC
# MAGIC Los identificadores numéricos corresponden a las categorías de la plataforma **Encuentros VA**, los que empiezan por `CMOD` a **Modulos VA**, y `-1` significa "Sin Información".

# COMMAND ----------

spark.sql(f"""
CREATE OR REPLACE TABLE {FQ}.ao_categoria (
  Id_Categoria STRING COMMENT 'Identificador de la categoría. Los valores numéricos corresponden a las categorías de Encuentros VA; los que empiezan por CMOD corresponden a Modulos VA; -1 significa Sin Información.',
  Categoria STRING COMMENT 'Nombre de la categoría de la formación (por ejemplo Conocimiento regulatorio, Habilidades digitales, Idiomas, Competencias y liderazgo).'
) COMMENT 'Categorías en las que se agrupa el catálogo de formaciones. Se une con ao_catalogo_formaciones por Id_Categoria. DATOS SINTÉTICOS para el taller.'
""")

spark.sql(f"""
INSERT INTO {FQ}.ao_categoria VALUES
  ('1','Competencias y liderazgo'),('2','Habilidades digitales'),('3','Bienestar y cultura'),
  ('4','Comunicación y negociación'),('5','Servicio y experiencia del cliente'),
  ('CMOD01','Conocimiento regulatorio'),('CMOD02','Idiomas'),('CMOD03','Seguros y gestión de riesgos'),
  ('CMOD04','Inteligencia artificial'),('-1','Sin Información')
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Subtemas
# MAGIC
# MAGIC Treinta y seis subtemas, cuatro por categoría, y dos códigos especiales: `-1` "Sin información" y `-2` "No aplica".

# COMMAND ----------

spark.sql(f"""
CREATE OR REPLACE TABLE {FQ}.ao_subtema (
  Id_Subtema STRING COMMENT 'Identificador del subtema. -1 significa Sin información y -2 significa No aplica.',
  Subtema STRING COMMENT 'Nombre del subtema de la formación (por ejemplo Escuela corporativa, Derecho contractual, Salud financiera, SOX).'
) COMMENT 'Subtemas del catálogo de formaciones. Se une con ao_catalogo_formaciones por Id_Subtema. DATOS SINTÉTICOS para el taller.'
""")

spark.sql(f"""
INSERT INTO {FQ}.ao_subtema
SELECT cast(i + 1 AS string), n
FROM (SELECT posexplode(array(
  'Liderazgo situacional','Feedback y conversaciones difíciles','Gestión del cambio','Escuela corporativa',
  'Excel para análisis','Visualización de datos','Fundamentos de SQL','Alfabetización en datos',
  'Bienestar emocional','Diversidad e inclusión','Cultura y propósito','Salud financiera',
  'Comunicación efectiva','Presentaciones de alto impacto','Negociación','Trabajo en equipo',
  'Servicio al cliente','Experiencia de cliente','Manejo de quejas y reclamos','Venta consultiva',
  'Derecho contractual','SOX','Protección de datos personales','Prevención de lavado de activos',
  'Inglés conversacional','Inglés de negocios','Portugués básico','Inglés técnico para seguros',
  'Fundamentos de seguros','Suscripción de riesgos','Gestión de siniestros','Seguros de salud y riesgos laborales',
  'IA generativa para el trabajo','Cómo escribir buenos prompts','Uso ético y responsable de la IA','Automatización de tareas con IA')) AS (i, n))
""")

spark.sql(f"INSERT INTO {FQ}.ao_subtema VALUES ('-1','Sin información'),('-2','No aplica')")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Catálogo de formaciones
# MAGIC
# MAGIC 150 formaciones y 20 columnas. Tiene a propósito las particularidades de un dato real, para que Genie y ustedes las encuentren:
# MAGIC
# MAGIC | Particularidad | Cómo se ve |
# MAGIC |---|---|
# MAGIC | Duraciones como texto con coma decimal | `Duracion = '2,00'`; no se pueden sumar sin convertir |
# MAGIC | Códigos especiales | `Id_Categoria = '-1'`, `Id_Subtema = '-2'` o `'-1'`, `Id_Certificacion_SF = '-1'` |
# MAGIC | Fecha no informada | `Fecha_Inicio` y `Fecha_Fin` en `1969-12-31 19:00` (hora de Colombia), que es el cero de Unix |
# MAGIC | Valores sin clasificar | `Modalidad`, `Tipo` y `Nivel_Dominio` con `Sin Clasificar` |
# MAGIC | Columna casi vacía | `Publico_Priorizado` es nulo en 89 de las 150 formaciones |

# COMMAND ----------

spark.sql(f"""
CREATE OR REPLACE TABLE {FQ}.ao_catalogo_formaciones (
  Id_Formacion STRING COMMENT 'Identificador único de la formación. Llave primaria; se relaciona con ao_asistencias_formaciones.',
  Nombre_Formacion STRING COMMENT 'Nombre de la formación.',
  Id_Categoria STRING COMMENT 'Identificador de la categoría de la formación; se une con ao_categoria.',
  Id_Cluster STRING COMMENT 'Identificador del cluster al que pertenece la formación (por ejemplo 01, 02, 04).',
  Id_Eje_Tematico STRING COMMENT 'Identificador del eje temático de la formación (por ejemplo 001, 009).',
  Id_Subtema STRING COMMENT 'Identificador del subtema; se une con ao_subtema. -2 indica que la formación no tiene subtema.',
  Modalidad STRING COMMENT 'Modalidad de la formación: Virtual, Presencial, Híbrido o Sin Clasificar.',
  Tipo STRING COMMENT 'Tipo de formación: Formativo, Informativo, Acompañamiento equipo, Acompañamiento grupal, Acompañamiento individual o Sin Clasificar.',
  Fuente_Plataforma STRING COMMENT 'Plataforma de la que proviene la formación: Encuentros VA o Modulos VA.',
  Tipo_Fuente STRING COMMENT 'Tipo de fuente de la formación (por ejemplo Interna).',
  Duracion STRING COMMENT 'Duración de la formación en horas, almacenada como texto con coma decimal (por ejemplo 2,00).',
  Duracion_otros_recursos STRING COMMENT 'Duración en horas de otros recursos asociados a la formación, almacenada como texto con coma decimal.',
  Duracion_Total STRING COMMENT 'Duración total en horas: Duracion más Duracion_otros_recursos, almacenada como texto con coma decimal.',
  Nivel_Dominio STRING COMMENT 'Nivel de dominio que busca la formación: Conoce, Aplica, Desarrolla, En desarrollo, No aplica o Sin Clasificar.',
  Responsable STRING COMMENT 'Nombre de la persona responsable de la formación (puede ser No aplica o Sin Clasificar).',
  Segmento STRING COMMENT 'Segmento de publicación o visualización de la formación en la plataforma (por ejemplo Encuentro sincrónico - genérico).',
  Id_Certificacion_SF STRING COMMENT 'Identificador de la certificación en SuccessFactors asociada a la formación. -1 indica que no tiene certificación.',
  Publico_Priorizado STRING COMMENT 'Público priorizado de la formación (por ejemplo Comercial, Líderes, TH en salud, TI, ARL). Es nulo si no aplica.',
  Fecha_Inicio TIMESTAMP COMMENT 'Fecha de inicio de la formación. 1969-12-31 19:00 significa fecha no informada.',
  Fecha_Fin TIMESTAMP COMMENT 'Fecha de fin de la formación. 1969-12-31 19:00 significa fecha no informada.'
) COMMENT 'Catálogo de formaciones: una fila por formación. Se une con ao_categoria, ao_subtema y ao_asistencias_formaciones. DATOS SINTÉTICOS para el taller.'
""")

spark.sql(f"""
INSERT INTO {FQ}.ao_catalogo_formaciones
SELECT concat('FOR-', lpad(cast(n + 1 AS string), 4, '0')),
  concat(sub_nombre, ': ', element_at(array('introducción','fundamentos','práctica','avanzado','taller'), lvl + 1)),
  CASE WHEN h1 < 3 THEN '-1' WHEN cat_idx < 5 THEN cast(cat_idx + 1 AS string) ELSE concat('CMOD', lpad(cast(cat_idx - 4 AS string), 2, '0')) END,
  lpad(cast(cat_idx % 5 + 1 AS string), 2, '0'),
  lpad(cast(sub_idx div 3 + 1 AS string), 3, '0'),
  CASE WHEN h2 < 8 THEN '-2' WHEN h2 < 10 THEN '-1' ELSE cast(sub_idx + 1 AS string) END,
  CASE WHEN cat_idx < 5 THEN CASE WHEN h3 < 45 THEN 'Virtual' WHEN h3 < 75 THEN 'Presencial' WHEN h3 < 95 THEN 'Híbrido' ELSE 'Sin Clasificar' END
       ELSE CASE WHEN h3 < 95 THEN 'Virtual' ELSE 'Sin Clasificar' END END,
  CASE WHEN cat_idx < 5 THEN element_at(array('Formativo','Formativo','Formativo','Informativo','Acompañamiento equipo','Acompañamiento grupal','Acompañamiento individual','Sin Clasificar'), h4 % 8 + 1)
       ELSE CASE WHEN h4 < 90 THEN 'Formativo' ELSE 'Informativo' END END,
  CASE WHEN cat_idx < 5 THEN 'Encuentros VA' ELSE 'Modulos VA' END,
  'Interna',
  replace(format_string('%.2f', dur), '.', ','),
  replace(format_string('%.2f', otr), '.', ','),
  replace(format_string('%.2f', dur + otr), '.', ','),
  CASE WHEN h5 < 6 THEN 'Sin Clasificar' WHEN h5 < 10 THEN 'No aplica' ELSE element_at(array('Conoce','Conoce','Aplica','Desarrolla','En desarrollo'), lvl + 1) END,
  CASE WHEN h6 % 14 = 12 THEN 'No aplica' WHEN h6 % 14 = 13 THEN 'Sin Clasificar'
       ELSE element_at(array('María Fernanda Gómez','Carlos Andrés Restrepo','Luisa Marcela Ocampo','Juan Pablo Vélez','Diana Carolina Muñoz','Andrés Felipe Zapata','Natalia Arango','Santiago Cárdenas','Paula Andrea Jaramillo','Sebastián Hoyos','Laura Cristina Mejía','Camilo Agudelo'), h6 % 14 + 1) END,
  CASE WHEN cat_idx < 5 THEN element_at(array('Encuentro sincrónico - genérico','Encuentro sincrónico - genérico','Encuentro sincrónico - comercial','Encuentro sincrónico - líderes','Encuentro asincrónico - genérico'), h7 % 5 + 1)
       ELSE element_at(array('Módulo virtual - genérico','Módulo virtual - genérico','Módulo virtual - normativo'), h7 % 3 + 1) END,
  CASE WHEN h8 < 20 THEN concat('CERT-', lpad(cast(n + 1 AS string), 4, '0')) ELSE '-1' END,
  CASE WHEN h9 < 40 THEN element_at(array('Comercial','Líderes','TH en salud','TI','ARL'), h9 % 5 + 1) ELSE NULL END,
  CASE WHEN h10 < 35 THEN timestamp_seconds(0) ELSE timestamp_seconds(unix_timestamp(timestamp'2024-01-15 00:00:00') + cast(h10 * 9 * 86400 AS bigint)) END,
  CASE WHEN h10 < 35 THEN timestamp_seconds(0) ELSE timestamp_seconds(unix_timestamp(timestamp'2024-01-15 00:00:00') + cast((h10 * 9 + 30 + h11 * 3) * 86400 AS bigint)) END
FROM (
  SELECT n, sub_idx, lvl, cat_idx, s.Subtema AS sub_nombre,
    abs(hash(n, 1)) % 100 AS h1, abs(hash(n, 2)) % 100 AS h2, abs(hash(n, 3)) % 100 AS h3, abs(hash(n, 4)) % 100 AS h4,
    abs(hash(n, 5)) % 100 AS h5, abs(hash(n, 6)) % 100 AS h6, abs(hash(n, 7)) % 100 AS h7, abs(hash(n, 8)) % 100 AS h8,
    abs(hash(n, 9)) % 100 AS h9, abs(hash(n, 10)) % 100 AS h10, abs(hash(n, 11)) % 100 AS h11,
    cast(element_at(array(0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 8.0, 16.0), abs(hash(n, 12)) % 8 + 1) AS double) AS dur,
    cast(element_at(array(0.0, 0.0, 0.5, 1.0, 2.0), abs(hash(n, 13)) % 5 + 1) AS double) AS otr
  FROM (SELECT cast(id AS int) AS n, cast(id % 36 AS int) AS sub_idx, cast(id div 36 AS int) AS lvl, cast((id % 36) div 4 AS int) AS cat_idx FROM range(0, 150)) b
  JOIN {FQ}.ao_subtema s ON s.Id_Subtema = cast(b.sub_idx + 1 AS string)
)
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Asistencias
# MAGIC
# MAGIC 16.000 matrículas de unos 2.800 colaboradores, entre enero de 2025 y noviembre de 2026. Los valores siguen los comentarios de cada columna:
# MAGIC
# MAGIC | Columna | Valores |
# MAGIC |---|---|
# MAGIC | `Tipo_Matricula` | `manual` (la inscribe un administrador), `self` (autoinscripción), `cohort` (por cohorte o grupo) |
# MAGIC | `Estado_Matricula` | `Activa` o `Cancelada` |
# MAGIC | `Avance_Curso` | `Sin iniciar`, `En curso` o `Finalizado` (es un estado, no un porcentaje) |
# MAGIC | `Aprobacion_Curso` | `Aprobado` o `No Aprobado`; también aparece `No aprobado`. Es nulo mientras el curso no termina |
# MAGIC | `Calificacion` | Número de 0 a 5 guardado como texto |
# MAGIC
# MAGIC La aprobación depende de la modalidad (presencial más alta, virtual más baja) y baja en Idiomas. Las formaciones de Inteligencia artificial nacen en septiembre de 2025, así que en 2026 crecen mucho frente a 2025.

# COMMAND ----------

spark.sql(f"""
CREATE OR REPLACE TABLE {FQ}.ao_asistencias_formaciones (
  Documento STRING COMMENT 'Número de documento de identidad del colaborador matriculado.',
  Id_Formacion STRING COMMENT 'Identificador único de la formación o curso; se une con ao_catalogo_formaciones.',
  Tipo_Matricula STRING COMMENT 'Tipo de matrícula: manual (inscripción por un administrador), self (autoinscripción) o cohort (inscripción por cohorte o grupo).',
  Fecha_Matricula TIMESTAMP COMMENT 'Fecha y hora de la matrícula del colaborador.',
  Estado_Matricula STRING COMMENT 'Estado de la matrícula: Activa o Cancelada.',
  Correo STRING COMMENT 'Correo electrónico del colaborador.',
  Fecha_Inicio TIMESTAMP COMMENT 'Fecha y hora en que el colaborador inició el curso.',
  Fecha_Fin TIMESTAMP COMMENT 'Fecha y hora en que el colaborador terminó el curso.',
  Aprobacion_Curso STRING COMMENT 'Resultado del curso: Aprobado o No Aprobado.',
  Avance_Curso STRING COMMENT 'Estado de avance del colaborador en el curso: Sin iniciar, En curso o Finalizado.',
  Calificacion STRING COMMENT 'Calificación obtenida, valor numérico almacenado como texto, en escala de 0 a 5.'
) COMMENT 'Asistencias: una fila por matrícula de un colaborador en una formación. Se une con ao_catalogo_formaciones por Id_Formacion. DATOS SINTÉTICOS para el taller.'
""")

spark.sql(f"""
INSERT INTO {FQ}.ao_asistencias_formaciones
SELECT cast(10000000 + emp * 7919 AS string), Id_Formacion, tipo_m, fm, estado, concat('colaborador', cast(emp AS string), '@empresa-demo.com'),
  fi, ff,
  CASE WHEN avance = 'Finalizado' THEN CASE WHEN ha < p_apr THEN 'Aprobado' WHEN hb < 0.3 THEN 'No aprobado' ELSE 'No Aprobado' END ELSE NULL END,
  avance,
  CASE WHEN avance = 'Finalizado' THEN CASE WHEN ha < p_apr THEN cast(round(3.5 + hc * 1.5, 1) AS string) ELSE cast(round(1.0 + hc * 2.4, 1) AS string) END ELSE NULL END
FROM (
  SELECT s1.*,
    CASE WHEN avance = 'Sin iniciar' THEN NULL
         ELSE least(timestamp_seconds(unix_timestamp(fm) + cast(hi * 9 * 86400 AS bigint)), timestamp'2026-11-30 17:00:00') END AS fi,
    CASE WHEN avance = 'Finalizado'
         THEN least(timestamp_seconds(unix_timestamp(fm) + cast((hi * 9 + 3 + hf * 38) * 86400 AS bigint)), timestamp'2026-11-30 17:00:00') ELSE NULL END AS ff
  FROM (
    SELECT s0.*, c.Id_Formacion,
      CASE c.Modalidad WHEN 'Presencial' THEN 0.92 WHEN 'Híbrido' THEN 0.86 WHEN 'Virtual' THEN 0.79 ELSE 0.84 END - CASE WHEN c.Id_Categoria = 'CMOD02' THEN 0.10 ELSE 0.0 END AS p_apr,
      CASE WHEN s0.u2 < 0.07 THEN 'Cancelada' ELSE 'Activa' END AS estado,
      CASE WHEN s0.u2 < 0.07 THEN CASE WHEN s0.u3 < 0.6 THEN 'Sin iniciar' ELSE 'En curso' END
           WHEN s0.fm < timestamp'2026-09-01 00:00:00' THEN CASE WHEN s0.u3 < 0.78 THEN 'Finalizado' WHEN s0.u3 < 0.90 THEN 'En curso' ELSE 'Sin iniciar' END
           WHEN s0.fm < timestamp'2026-11-10 00:00:00' THEN CASE WHEN s0.u3 < 0.25 THEN 'Finalizado' WHEN s0.u3 < 0.60 THEN 'En curso' ELSE 'Sin iniciar' END
           ELSE CASE WHEN s0.u3 < 0.03 THEN 'Finalizado' WHEN s0.u3 < 0.25 THEN 'En curso' ELSE 'Sin iniciar' END END AS avance,
      CASE WHEN c.Id_Categoria = 'CMOD01' AND s0.tm < 60 THEN 'manual' WHEN s0.tm < 25 THEN 'manual' WHEN s0.tm < 65 THEN 'self' ELSE 'cohort' END AS tipo_m
    FROM (
      SELECT r, emp, concat('FOR-', lpad(cast(form_n + 1 AS string), 4, '0')) AS fid,
        CASE WHEN (form_n % 36) div 4 = 8
             THEN timestamp_seconds(unix_timestamp(timestamp'2025-09-01 08:00:00') + cast(uf * 451 * 86400 AS bigint))
             ELSE timestamp_seconds(unix_timestamp(timestamp'2025-01-06 08:00:00') + cast(uf * 690 * 86400 AS bigint)) END AS fm,
        u2, u3, tm, ha, hc, hi, hf, hb
      FROM (
        SELECT id AS r,
          1 + cast(floor(pow({u('id', 11)}, 1.15) * 2800) AS int) AS emp,
          cast(floor(pow({u('id', 12)}, 1.4) * 150) AS int) AS form_n,
          {u('id', 13)} AS uf,
          {u('id', 14)} AS u2, {u('id', 15)} AS u3, {u('id', 16)} * 100 AS tm, {u('id', 17)} AS ha, {u('id', 18)} AS hc,
          {u('id', 19)} AS hi, {u('id', 20)} AS hf, {u('id', 21)} AS hb
        FROM range(1, 16001)
      )
    ) s0
    JOIN {FQ}.ao_catalogo_formaciones c ON c.Id_Formacion = s0.fid
  ) s1
) s2
""")

# COMMAND ----------

# MAGIC %md ## 6. Verificación

# COMMAND ----------

esperado = {
    "ao_asistencias_formaciones": 16000,
    "ao_catalogo_formaciones": 150,
    "ao_categoria": 10,
    "ao_subtema": 38,
}
columnas = {
    "ao_asistencias_formaciones": 11,
    "ao_catalogo_formaciones": 20,
    "ao_categoria": 2,
    "ao_subtema": 2,
}
for t, n in esperado.items():
    real = spark.table(f"{FQ}.{t}").count()
    ncol = len(spark.table(f"{FQ}.{t}").columns)
    ok = real == n and ncol == columnas[t]
    print(("OK   " if ok else "ERROR"), f"{t}: {real:,} filas, {ncol} columnas (esperado {n:,} y {columnas[t]})")
    assert ok, f"{t} no coincide con lo esperado"

# COMMAND ----------

# MAGIC %md
# MAGIC Una vista rápida de lo que van a preguntarle a Genie: matrículas por estado de avance y aprobación.

# COMMAND ----------

display(spark.sql(f"""
SELECT Avance_Curso, Aprobacion_Curso, count(*) AS matriculas
FROM {FQ}.ao_asistencias_formaciones
GROUP BY ALL
ORDER BY Avance_Curso, Aprobacion_Curso
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Listo
# MAGIC
# MAGIC Las tablas quedaron en el catálogo `taller_genie`, esquema `talento_humano` (o el que hayan escrito en los widgets de arriba).
# MAGIC
# MAGIC Siguiente paso: abran **Genie** en el menú lateral y sigan la guía `docs/GUIA_PASO_A_PASO.md`.
