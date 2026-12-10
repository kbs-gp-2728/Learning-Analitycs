# Esquema de eventos de Open edX (borrador v0.1)

> **Estado:** borrador de la semana 2. Los puntos marcados con ⚠️ deben verificarse en la documentación oficial antes de cerrar el esquema.
> **Aviso:** los eventos describen interacción registrada. No se interpretan automáticamente como aprendizaje o rendimiento.

## 1. Fuentes de investigación

### Documentación oficial de Open edX

| Recurso | Enlace |
|---|---|
| Referencia de eventos (portada) | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/index.html |
| Eventos en los *tracking logs* | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_logs/index.html |
| Ejemplo de un evento | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_logs/sample_events.html |
| Campos comunes | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_logs/common_fields.html |
| Eventos de estudiantes | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_logs/student_event_types.html |
| Eventos del equipo docente | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_logs/course_team_event_types.html |
| Lista alfabética de eventos | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/tracking_log_event_list.html |
| Eventos xAPI | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/xapi_events.html |
| Eventos Caliper | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/caliper_events.html |
| Referencias de datos | https://docs.openedx.org/en/ulmo/developers/references/internal_data_formats/data_references/index.html |
| Aspects (analítica de aprendizaje de Open edX) | https://docs.openedx.org/en/ulmo/developers/references/aspects_home.html |

### Preguntas que debe responder la investigación

- ¿Qué versión de Open edX generó los datos que usaremos? (los nombres de eventos pueden variar entre versiones).
- ¿Los datos vendrán como *tracking logs* JSON/JSONL o en otro formato (xAPI, Caliper)?
- ¿Qué tipos de evento incluimos en la v1 y cuáles quedan fuera?

## 2. Estructura general de un evento

Cada evento es un documento JSON. Los campos comunes están en el nivel raíz.

| Campo | Tipo | Descripción | v1 |
|---|---|---|---|
| `time` | string | Hora UTC del evento, formato `YYYY-MM-DDThh:mm:ss.xxxxxx` | Obligatorio |
| `event_type` | string | Tipo de evento. Sus valores dependen de `event_source` | Obligatorio |
| `name` | string | Tipo de evento. Cuando existe, **reemplaza** a `event_type` (eventos de servidor y móvil desde mayo de 2014) | Opcional |
| `event_source` | string | Origen: `browser`, `mobile`, `server` o `task` | Obligatorio |
| `username` | string | Usuario que generó el evento | Obligatorio (seudonimizar) |
| `context` | objeto | Información de contexto (ver sección 3) | Obligatorio |
| `event` | objeto | Datos específicos del evento; varían por tipo | Obligatorio |
| `session` | string | Clave de sesión de 32 caracteres. Solo en eventos de navegador y de inscripción del servidor | Opcional |
| `page` | string | URL de la página visitada al emitirse el evento | Opcional |
| `host` | string | Sitio visitado | Opcional |
| `ip` | string | Dirección IP (vacía en eventos móviles) | **Descartar** (dato personal) |
| `agent` | string | Cadena del navegador del usuario | Opcional |
| `accept_language` | string | Cabecera HTTP Accept-Language | Opcional |
| `referer` | string | Cabecera HTTP Referer | Opcional |

## 3. Campo `context`

### Presente en todos los eventos

| Campo | Tipo | Descripción |
|---|---|---|
| `course_id` | string | Curso que generó el evento |
| `org_id` | string | Organización que ofrece el curso |
| `path` | string | URL que generó el evento |
| `user_id` | número | Identificador de la persona que realiza la acción (seudonimizar) |

### Presentes solo en algunos eventos

| Campo | Tipo | Descripción |
|---|---|---|
| `course_user_tags` | objeto | Pares clave-valor de etiquetas del usuario en el curso |
| `module` | objeto | Componente involucrado (`display_name`, `usage_key`; para contenido de bibliotecas, también `original_usage_key` y `original_usage_version`) |

Los campos de `context` quedan en blanco cuando no se pueden determinar.

## 4. Categorías de eventos para la v1

> Leyenda: ✅ nombre verificado en la documentación oficial · ⚠️ verificar nombre y campos de `event` en la documentación.

### 4.1 Inscripción (responsable de investigar: Emilio)

| Evento | Estado |
|---|---|
| `edx.course.enrollment.activated` | ✅ |
| `edx.course.enrollment.deactivated` | ✅ |
| `edx.course.enrollment.mode_changed` | ✅ |
| `edx.course.enrollment.upgrade.clicked` | ✅ |

### 4.2 Navegación (responsable: Michael)

| Evento | Estado |
|---|---|
| `seq_goto`, `seq_next`, `seq_prev` | ⚠️ |
| `page_close` | ⚠️ |

### 4.3 Video (responsable: Michael)

| Evento | Estado |
|---|---|
| `stop_video` | ✅ (mencionado en el historial de la documentación) |
| `seek_video` | ✅ (mencionado en el historial de la documentación) |
| `load_video`, `play_video`, `pause_video` | ⚠️ |

### 4.4 Problemas y evaluaciones (responsable: Emilio)

| Evento | Estado |
|---|---|
| `problem_check`, `problem_save`, `showanswer` | ⚠️ |

### 4.5 Foros de discusión (responsable: Emilio)

| Evento | Estado |
|---|---|
| `edx.forum.searched` | ✅ (mencionado en el historial de la documentación) |
| Creación de hilos, respuestas y comentarios | ⚠️ |

### 4.6 Fuera de la v1

Marcar como "fuera de alcance" lo que decida el equipo, por ejemplo: eventos del equipo docente, certificados, cohortes, exámenes supervisados, ORA y notas. ⚠️ Decisión pendiente.

## 5. Ejemplo de evento (sintético)

```json
{
  "time": "2026-03-10T14:32:05.123456",
  "event_source": "server",
  "event_type": "edx.course.enrollment.activated",
  "name": "edx.course.enrollment.activated",
  "username": "usuario_ficticio_001",
  "context": {
    "course_id": "course-v1:DEMO+LA101+2026",
    "org_id": "DEMO",
    "path": "/change_enrollment",
    "user_id": 1001
  },
  "event": {}
}
```

> ⚠️ El contenido de `event` cambia según el tipo de evento. Completarlo con los campos reales de la documentación de cada tipo.

## 6. Reglas de validación propuestas

| # | Regla | Acción si falla |
|---|---|---|
| 1 | `time` presente y con formato válido | Rechazar y registrar el error |
| 2 | `event_source` ∈ {`browser`, `mobile`, `server`, `task`} | Rechazar y registrar el error |
| 3 | `event_type` o `name` presente (si hay `name`, tiene prioridad) | Rechazar y registrar el error |
| 4 | `context.course_id` presente | Marcar como "sin curso" y excluir del análisis por curso |
| 5 | `username` y `context.user_id` no vacíos | Excluir (la documentación indica que estos eventos se ignoren en el análisis: ocurre cuando la sesión expira con el navegador abierto) |
| 6 | Línea con JSON válido (en JSONL, una línea por evento) | Rechazar y registrar el error |

## 7. Seudonimización propuesta

| Campo | Tratamiento |
|---|---|
| `username` | Reemplazar por un identificador seudónimo (hash con sal) |
| `context.user_id` | Reemplazar por el mismo seudónimo |
| `ip` | Eliminar |
| `agent`, `referer`, `page`, `host` | Evaluar si se conservan o se eliminan |

La sal no se sube al repositorio (guardarla en `.env`).

## 8. Decisiones pendientes

- [ ] Versión de Open edX de los datos.
- [ ] Formato de entrada final (JSON, JSONL u otro).
- [ ] Lista final de tipos de evento de la v1.
- [ ] Método de seudonimización.
- [ ] Qué campos de `event` se extraen para cada tipo.

## 9. Responsables de investigación (semana 2)

| Persona | Tema |
|---|---|
| Eduardo | Estructura general y campos comunes (secciones 2 y 3) |
| Michael | Navegación y video |
| Emilio | Inscripción, problemas y foros |
| Pablo | Consolidación y decisiones de alcance |