"""
Punto de entrada de la aplicación Todos API.

Configura la instancia FastAPI, registra el router principal y expone
una landing page HTML en la ruta raíz.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from .database import init_db
from .router import router

_LANDING = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Todos API</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: system-ui, sans-serif;
      background: #f8fafc;
      color: #1e293b;
    }
    .card {
      text-align: center;
      padding: 3rem 4rem;
      background: #fff;
      border-radius: 1rem;
      box-shadow: 0 4px 24px rgba(0,0,0,.08);
    }
    h1 { font-size: 2rem; font-weight: 700; margin-bottom: .5rem; }
    .badge {
      display: inline-block;
      padding: .25rem .75rem;
      background: #eff6ff;
      color: #3b82f6;
      border-radius: 999px;
      font-size: .85rem;
      font-weight: 600;
      margin-bottom: 1.5rem;
    }
    p { color: #64748b; margin-bottom: 1.5rem; }
    .links { display: flex; gap: 1rem; justify-content: center; }
    a {
      padding: .5rem 1.25rem;
      border-radius: .5rem;
      font-size: .9rem;
      font-weight: 500;
      text-decoration: none;
    }
    .primary { background: #3b82f6; color: #fff; }
    .secondary { background: #f1f5f9; color: #475569; }
    a:hover { opacity: .85; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Todos API</h1>
    <span class="badge">v1.0.0</span>
    <p>API REST para gestión de tareas</p>
    <div class="links">
      <a class="primary" href="/docs">Documentación</a>
    </div>
  </div>
</body>
</html>
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la base de datos al arrancar y libera recursos al parar."""
    init_db()
    yield


app = FastAPI(title="Todos API", version="1.0.0", lifespan=lifespan)
app.include_router(router)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing():
    """Devuelve la landing page HTML con enlaces a la documentación interactiva."""
    return _LANDING
