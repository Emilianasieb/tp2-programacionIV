# Sistema de Biblioteca (FastAPI + SQLModel)

API REST para gestionar el catálogo de una biblioteca (autores, libros, socios) y sus préstamos, con reglas de negocio y tests.

## Requisitos
- Python 3.11 o superior

## Cómo correrlo

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

Por defecto usa SQLite en `./biblioteca.db` (se crea solo al arrancar). Para usar otra base, copiá `.env.example` como `.env` y cambiá `DATABASE_URL` (la app lo lee al arrancar con `python-dotenv`), por ejemplo `postgresql://usuario:clave@localhost/biblioteca` (en ese caso hay que instalar también `psycopg2-binary`).

## Cómo testear

```bash
pytest
```

Los tests usan una base SQLite **en memoria** nueva para cada test, así que no tocan la base real. `pytest.ini` ya activa el reporte de cobertura (`--cov=app`). Resultado actual: **54 tests, cobertura 99 %**.

Para ver la cobertura en HTML: `pytest --cov-report=html` y abrir `htmlcov/index.html`.

## Estructura

```
app/
  main.py              # crea la app, registra routers y traduce excepciones a HTTP
  dependencies.py      # inyección de dependencias: sesión -> repositories -> service
  routers/             # capa API: endpoints, uno por entidad
  services/            # lógica de negocio: una clase por entidad (AutorService, ...)
  repositories/        # acceso a datos: una clase por entidad (AutorRepository, ...)
    database.py        # engine, get_session y creación de tablas
  models/              # tablas SQLModel, esquemas Create / Update / Read
    excepciones.py     # NoEncontrado (404), Conflicto (409), Prohibido (403)
tests/
  test_autores.py, test_libros.py, test_socios.py, test_prestamos.py   # endpoints y reglas
  test_repositories.py   # repositories contra la base en memoria
  test_services.py       # PrestamoService con repositories falsos (sin base)
  test_arquitectura.py   # controla que cada capa respete su responsabilidad
```

### Capas

Cada capa solo conoce a la de abajo: **router → service → repository → base de datos**.

| Capa | Responsabilidad | No hace |
|---|---|---|
| `routers/` | Recibe la request, valida el JSON, devuelve la respuesta y el código HTTP | Reglas de negocio, consultas, usar la sesión |
| `services/` | Reglas de negocio; lanza excepciones de dominio | HTTP, SQL, `commit`; no recibe la sesión ni sabe dónde está la base |
| `repositories/` | Todo el acceso a datos: `select`, `add`, `commit`, `refresh`, `delete` | Reglas de negocio |
| `models/` | Entidades, esquemas y excepciones de dominio | — |

### Cómo se conectan (`app/dependencies.py`)

Para cada request, FastAPI abre una sesión (`get_session`), crea los repositories con esa sesión, crea el service pasándole los repositories en el constructor y se lo entrega al router:

```python
def get_prestamo_service(session: SessionDep) -> PrestamoService:
    return PrestamoService(
        PrestamoRepository(session), SocioRepository(session), LibroRepository(session)
    )

PrestamoServiceDep = Annotated[PrestamoService, Depends(get_prestamo_service)]

@router.post("/prestamos")
def registrar_prestamo(datos: PrestamoCreate, service: PrestamoServiceDep): ...
```

Si una regla no se cumple, el service lanza una excepción de dominio y `main.py` la convierte en la respuesta HTTP (404, 403 o 409).

## Modelo de datos

| Entidad | Campos |
|---|---|
| `Autor` | id, nombre, nacionalidad |
| `Libro` | id, titulo, isbn (único), stock (≥ 0), anio |
| `LibroAutor` | libro_id, autor_id (clave primaria compuesta) |
| `Socio` | id, nombre, email (único), activo |
| `Prestamo` | id, socio_id, libro_id, fecha_prestamo, fecha_vencimiento, fecha_devolucion (null = activo), multa |

Relaciones: Libro N-N Autor (a través de `LibroAutor`), Préstamo N-1 Socio, Préstamo N-1 Libro.

## Endpoints

| Método | Ruta | Descripción | Éxito |
|---|---|---|---|
| GET / POST | `/autores` | Listar / crear | 200 / 201 |
| GET / PATCH / DELETE | `/autores/{id}` | Ver / modificar / borrar | 200 / 200 / 204 |
| GET / POST | `/libros` | Listar (incluye autores) / crear | 200 / 201 |
| GET | `/libros?disponibles=true` | Libros con stock > 0 (`false` = sin stock) | 200 |
| GET / PATCH / DELETE | `/libros/{id}` | Ver / modificar / borrar | 200 / 200 / 204 |
| POST | `/libros/{id}/autores/{autor_id}` | Asocia un autor al libro | 201 |
| GET / POST | `/socios` | Listar / crear | 200 / 201 |
| GET / PATCH / DELETE | `/socios/{id}` | Ver / modificar / borrar | 200 / 200 / 204 |
| GET | `/socios/{id}/prestamos?activos=true` | Préstamos del socio (`true` = sin devolver) | 200 |
| GET | `/prestamos`, `/prestamos/{id}` | Listar / ver | 200 |
| POST | `/prestamos` | Registra un préstamo | 201 |
| POST | `/prestamos/{id}/devolucion` | Registra la devolución | 200 |

`POST /prestamos` recibe `{"socio_id": 1, "libro_id": 2}` y opcionalmente `"fecha_prestamo": "2026-11-01"` (si no, hoy).
`POST /prestamos/{id}/devolucion` acepta body vacío o `{"fecha_devolucion": "2026-11-20"}` (si no, hoy).

## Reglas de negocio

| # | Regla | Error | Dónde |
|---|---|---|---|
| 1 | Máximo 3 préstamos activos por socio | 409 | `services/prestamo_service.py` |
| 2 | Sin stock no se presta; al prestar se descuenta 1 | 409 | `services/prestamo_service.py` |
| 3 | Socio inactivo no puede pedir préstamos | 403 | `services/prestamo_service.py` |
| 4 | `fecha_vencimiento = fecha_prestamo + 14 días` | – | `services/prestamo_service.py` |
| 5 | Al devolver se repone stock y multa = $100 × días de atraso | – | `services/prestamo_service.py` |
| 6 | No se devuelve un préstamo ya devuelto | 409 | `services/prestamo_service.py` |
| 7 | Recurso inexistente | 404 | `obtener()` de cada service |
| 8 | ISBN o email duplicado (al crear y al modificar) | 409 | `services/libro_service.py`, `services/socio_service.py` |

Decisiones extra:
- Datos mal formados (stock negativo, email inválido, nombre vacío) → **422**, lo valida FastAPI/Pydantic antes de llegar al service.
- Asociar dos veces el mismo autor al mismo libro → 409.
- No se borra un libro ni un socio que tenga préstamos registrados → 409 (al socio se lo puede marcar `activo: false`).
- Devolver con fecha anterior a la del préstamo → 409.

## Pendiente (opcional de la consigna)
Roles `bibliotecario` y `socio` con autenticación: no implementado.
