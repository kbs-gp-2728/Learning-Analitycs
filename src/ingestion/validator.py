"""Lectura y validacion de eventos de Open edX (JSON/JSONL).

Reglas segun docs/esquema_eventos.md, seccion 6.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

VALID_SOURCES = {"browser", "mobile", "server", "task"}


def parse_time(value):
    """Acepta hora con o sin desplazamiento y la normaliza a UTC."""
    if not isinstance(value, str) or not value:
        raise ValueError("time ausente o no es texto")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def validate_event(raw):
    """Devuelve (evento_normalizado, None) si es valido, o (None, motivo)."""
    # Regla 1: time
    try:
        time_utc = parse_time(raw.get("time"))
    except (ValueError, TypeError) as e:
        return None, f"regla 1: time invalido ({e})"

    # Regla 2: event_source
    source = raw.get("event_source")
    if source not in VALID_SOURCES:
        return None, f"regla 2: event_source invalido ({source!r})"

    # Regla 3: event_type o name (name tiene prioridad)
    event_type = raw.get("name") or raw.get("event_type")
    if not event_type:
        return None, "regla 3: falta event_type y name"

    context = raw.get("context") or {}

    # Regla 5: usuario presente
    username = raw.get("username")
    user_id = context.get("user_id")
    if not username or user_id in (None, ""):
        return None, "regla 5: username o user_id vacio"

    # Regla 4: curso presente (se conserva, pero se marca)
    course_id = context.get("course_id") or None

    # Regla 7: event puede venir como texto JSON
    payload = raw.get("event", {})
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            payload = {"_raw": payload}

    # Regla 8: problem_check del navegador no cuenta (evita duplicar)
    contar = not (event_type == "problem_check" and source == "browser")

    return {
        "time": time_utc,
        "event_source": source,
        "event_type": event_type,
        "username": username,
        "user_id": user_id,
        "course_id": course_id,
        "session": raw.get("session"),
        "event": payload,
        "contar": contar,
    }, None


def read_events(path):
    """Lee un archivo JSONL y devuelve (eventos_validos, errores)."""
    validos, errores = [], []
    with Path(path).open(encoding="utf-8") as f:
        for n, linea in enumerate(f, start=1):
            linea = linea.strip()
            if not linea:
                continue
            try:
                raw = json.loads(linea)  # Regla 6
            except json.JSONDecodeError:
                errores.append((n, "regla 6: JSON invalido"))
                continue
            evento, motivo = validate_event(raw)
            if evento is None:
                errores.append((n, motivo))
            else:
                validos.append(evento)
    return validos, errores


if __name__ == "__main__":
    import sys

    ruta = sys.argv[1] if len(sys.argv) > 1 else "data/sample/eventos_sinteticos.jsonl"
    ok, mal = read_events(ruta)
    print(f"Validos: {len(ok)} | Rechazados: {len(mal)}")
    for n, motivo in mal[:10]:
        print(f"  linea {n}: {motivo}")