"""Controla que cada capa respete su responsabilidad.

Si alguien pone una consulta en un service o usa la sesión en un router,
estos tests fallan.
"""
from pathlib import Path

APP = Path(__file__).parent.parent / "app"

ACCESO_A_DATOS = [
    "sqlmodel import", "from sqlalchemy", "Session", "select(",
    "session.", ".commit(", "get_session",
]


def _codigo(carpeta: str) -> dict[str, str]:
    return {f.name: f.read_text(encoding="utf-8") for f in (APP / carpeta).glob("*.py")}


def test_los_services_no_conocen_la_base_de_datos():
    for nombre, codigo in _codigo("services").items():
        for texto in ACCESO_A_DATOS:
            assert texto not in codigo, f"services/{nombre} usa {texto!r}"


def test_los_services_no_conocen_http():
    for nombre, codigo in _codigo("services").items():
        for texto in ["fastapi", "HTTPException", "status_code"]:
            assert texto not in codigo, f"services/{nombre} usa {texto!r}"


def test_los_routers_solo_hablan_con_services():
    for nombre, codigo in _codigo("routers").items():
        for texto in ACCESO_A_DATOS + ["app.repositories"]:
            assert texto not in codigo, f"routers/{nombre} usa {texto!r}"
