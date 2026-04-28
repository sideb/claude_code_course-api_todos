# claude_code_course-api_todos

API REST para gestión de tareas construida con **FastAPI** y **SQLite** (sin ORM).

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/api/todos` | Lista todas las tareas. Acepta `?status=pending\|done` |
| `GET` | `/api/todos/{id}` | Devuelve el detalle de una tarea |
| `POST` | `/api/todos` | Crea una nueva tarea |
| `PATCH` | `/api/todos/{id}` | Actualiza título, descripción o estado |
| `DELETE` | `/api/todos/{id}` | Elimina una tarea |

## Puesta en marcha

```bash
# Crear entorno virtual e instalar dependencias
python3 -m venv .venv --without-pip
curl -sS https://bootstrap.pypa.io/get-pip.py | .venv/bin/python3
make install

# Arrancar el servidor (puerto 8000)
make run
```

La documentación interactiva queda disponible en `http://localhost:8000/docs`.

## Tests

```bash
make test
```

19 tests automatizados con **pytest** y **httpx**, cada uno con su propia base de datos aislada en memoria.
