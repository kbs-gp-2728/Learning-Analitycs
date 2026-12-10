"""Genera eventos sinteticos de Open edX en formato JSONL.

Uso:
    python -m src.ingestion.generate_synthetic
    python -m src.ingestion.generate_synthetic --usuarios 50 --salida data/sample/eventos_sinteticos.jsonl
"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

COURSE_ID = "course-v1:DEMO+LA101+2026"
ORG_ID = "DEMO"
SEQUENCES = [f"block-v1:DEMO+LA101+2026+type@sequential+block@seq{i:02d}" for i in range(1, 9)]
VIDEOS = [f"video_demo_{i:02d}" for i in range(1, 6)]
PROBLEMS = [f"block-v1:DEMO+LA101+2026+type@problem+block@prob{i:02d}" for i in range(1, 11)]
PAGE_BASE = f"https://ejemplo.edu/courses/{COURSE_ID}/courseware"

# Pesos de actividad: mas movimiento en la tarde-noche y entre semana
HOUR_WEIGHTS = [1, 1, 1, 1, 1, 2, 3, 5, 6, 6, 5, 5, 4, 5, 6, 6, 5, 5, 6, 8, 9, 8, 5, 2]
DAY_WEIGHTS = [10, 10, 9, 9, 7, 4, 5]  # lunes a domingo


def fmt_browser(dt):
    """Navegador: hora sin desplazamiento (como en la doc de campos comunes)."""
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")


def fmt_server(dt):
    """Servidor: hora con +00:00 (como en el ejemplo oficial)."""
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f") + "+00:00"


def base_context(user_id, path="/event"):
    return {"course_id": COURSE_ID, "org_id": ORG_ID, "user_id": user_id, "path": path}


def ev_enrollment(dt, username, user_id):
    return {
        "time": fmt_server(dt),
        "event_source": "server",
        "event_type": "edx.course.enrollment.activated",
        "name": "edx.course.enrollment.activated",
        "username": username,
        "context": base_context(user_id, "/change_enrollment"),
        "event": {},
    }


def ev_browser(dt, username, user_id, session, event_type, payload):
    return {
        "time": fmt_browser(dt),
        "event_source": "browser",
        "event_type": event_type,
        "username": username,
        "session": session,
        "context": base_context(user_id),
        "event": payload,
        "page": PAGE_BASE,
    }


def ev_problem(dt, username, user_id, rng):
    pid = rng.choice(PROBLEMS)
    return {
        "time": fmt_server(dt),
        "event_source": "server",
        "event_type": "problem_check",
        "username": username,
        "context": base_context(user_id, f"/courses/{COURSE_ID}/xblock/handler/problem_check"),
        "event": {
            "problem_id": pid,
            "answers": {"input_1": ["choice_0"]},
            "attempts": rng.randint(1, 3),
            "max_grade": 1,
        },
        "page": "x_module",
    }


def ev_forum(dt, username, user_id):
    return {
        "time": fmt_server(dt),
        "event_source": "server",
        "event_type": "edx.forum.thread.created",
        "name": "edx.forum.thread.created",
        "username": username,
        "context": base_context(user_id, "/discussion/threads"),
        "event": {"commentable_id": "general", "title_truncated": False},
    }


def session_events(start, username, user_id, rng):
    """Una sesion de estudio: navega, ve videos y resuelve problemas."""
    session = "".join(rng.choice("0123456789abcdef") for _ in range(32))
    events = []
    t = start
    seq = rng.choice(SEQUENCES)
    events.append(ev_browser(t, username, user_id, session, "seq_goto",
                             {"id": seq, "old": 1, "new": rng.randint(2, 5)}))
    for _ in range(rng.randint(3, 15)):
        t += timedelta(seconds=rng.randint(15, 180))
        r = rng.random()
        if r < 0.30:
            vid = rng.choice(VIDEOS)
            pos = round(rng.uniform(0, 600), 1)
            events.append(ev_browser(t, username, user_id, session, "play_video",
                                     {"id": vid, "code": "ABCDEFGHIJK", "currentTime": pos, "speed": "1.0"}))
            t += timedelta(seconds=rng.randint(30, 300))
            events.append(ev_browser(t, username, user_id, session, "pause_video",
                                     {"id": vid, "code": "ABCDEFGHIJK", "currentTime": pos + 60, "speed": "1.0"}))
        elif r < 0.60:
            events.append(ev_problem(t, username, user_id, rng))
        elif r < 0.90:
            events.append(ev_browser(t, username, user_id, session, "seq_next",
                                     {"id": rng.choice(SEQUENCES), "old": 2, "new": 3}))
        else:
            events.append(ev_forum(t, username, user_id))
    return events


def generar(n_usuarios, inicio, fin, seed):
    rng = random.Random(seed)
    todos = []
    dias = (fin - inicio).days
    for u in range(1, n_usuarios + 1):
        username = f"usuario_ficticio_{u:03d}"
        user_id = 1000 + u
        enrol = inicio + timedelta(hours=rng.randint(0, 72))
        todos.append(ev_enrollment(enrol, username, user_id))
        # cada usuario tiene un "nivel de actividad" distinto
        actividad = rng.uniform(0.2, 1.0)
        for d in range(dias):
            dia = inicio + timedelta(days=d)
            if rng.random() < DAY_WEIGHTS[dia.weekday()] / 10 * actividad * 0.6:
                hora = rng.choices(range(24), weights=HOUR_WEIGHTS)[0]
                start = dia.replace(hour=hora, minute=rng.randint(0, 59), second=rng.randint(0, 59))
                todos.extend(session_events(start, username, user_id, rng))
    todos.sort(key=lambda e: e["time"][:26])
    return todos


def main():
    p = argparse.ArgumentParser(description="Genera eventos sinteticos de Open edX (JSONL)")
    p.add_argument("--usuarios", type=int, default=30)
    p.add_argument("--inicio", default="2026-09-01")
    p.add_argument("--fin", default="2026-12-01")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--salida", default="data/sample/eventos_sinteticos.jsonl")
    a = p.parse_args()

    inicio = datetime.fromisoformat(a.inicio).replace(tzinfo=timezone.utc)
    fin = datetime.fromisoformat(a.fin).replace(tzinfo=timezone.utc)
    eventos = generar(a.usuarios, inicio, fin, a.seed)

    salida = Path(a.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with salida.open("w", encoding="utf-8") as f:
        for e in eventos:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"{len(eventos)} eventos escritos en {salida}")


if __name__ == "__main__":
    main()