from src.ingestion.validator import validate_event, parse_time


def evento_base(**cambios):
    e = {
        "time": "2026-03-10T14:32:05.123456",
        "event_source": "browser",
        "event_type": "seq_goto",
        "username": "usuario_ficticio_001",
        "context": {"course_id": "course-v1:DEMO+LA101+2026", "user_id": 1001},
        "event": {},
    }
    e.update(cambios)
    return e


def test_acepta_time_con_y_sin_offset():
    a = parse_time("2026-03-10T14:32:05.123456")
    b = parse_time("2026-03-10T14:32:05.123456+00:00")
    assert a == b


def test_evento_valido():
    ev, motivo = validate_event(evento_base())
    assert motivo is None
    assert ev["event_type"] == "seq_goto"


def test_rechaza_time_invalido():
    ev, motivo = validate_event(evento_base(time="no-es-fecha"))
    assert ev is None and "regla 1" in motivo


def test_rechaza_event_source_invalido():
    ev, motivo = validate_event(evento_base(event_source="otro"))
    assert ev is None and "regla 2" in motivo


def test_name_tiene_prioridad():
    ev, _ = validate_event(evento_base(name="edx.video.played"))
    assert ev["event_type"] == "edx.video.played"


def test_rechaza_usuario_vacio():
    ev, motivo = validate_event(evento_base(username=""))
    assert ev is None and "regla 5" in motivo


def test_problem_check_navegador_no_cuenta():
    ev, _ = validate_event(evento_base(event_type="problem_check"))
    assert ev["contar"] is False


def test_problem_check_servidor_si_cuenta():
    ev, _ = validate_event(evento_base(event_type="problem_check", event_source="server"))
    assert ev["contar"] is True