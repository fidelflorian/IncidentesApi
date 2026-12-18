# API de Incidentes de Soporte (SWA 540)

API REST (FastAPI + SQLAlchemy) para registrar, clasificar, consultar y actualizar incidentes de soporte.

## Estructura
```
app/domain/   reglas, entidades, puertos y casos de uso (sin FastAPI ni SQLAlchemy)
app/infra/    BD (SQLAlchemy), repositorio, adaptador al sistema heredado
app/main.py   API HTTP y traducción de errores
app/schemas.py validación de entrada/salida
tests/        pruebas PyTest      scripts/  datos de prueba, carga y cProfile
config/       configuración por entorno      docs/  informe y evidencias
```

## Instalación
```
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

## Configuración (variables de entorno o `config/<APP_ENV>.env`)
| Variable | Descripción | Defecto |
|---|---|---|
| `APP_ENV` | `dev`, `prod`... elige `config/<APP_ENV>.env` | `dev` |
| `DATABASE_URL` | URL SQLAlchemy (SQLite o PostgreSQL) | `sqlite:///./incidentes.db` |
| `API_KEY` | si se define, se exige cabecera `X-API-Key` | vacío |
| `LOG_LEVEL` | nivel de logs | `INFO` |

Para producción copie `config/prod.env.example` a `config/prod.env` (no se versiona).

## Ejecución
```
uvicorn app.main:app_factory --factory --reload
```
Documentación interactiva: http://127.0.0.1:8000/docs

Ejemplo:
```
curl -X POST http://127.0.0.1:8000/incidentes -H "Content-Type: application/json" -d "{\"institucion\":\"Hospital Regional Norte\",\"servicio\":\"historia_clinica\",\"descripcion\":\"El sistema no responde desde las 8:00\",\"impacto\":\"alto\",\"personas_afectadas\":250}"
curl http://127.0.0.1:8000/incidentes
```

| Método y ruta | Descripción | Errores |
|---|---|---|
| `POST /incidentes` | crear | 422 inválido, 409 duplicado |
| `GET /incidentes?estado=&limite=&desplazamiento=` | listar | 422 |
| `GET /incidentes/{id}` | consultar | 404 |
| `PATCH /incidentes/{id}` | cambiar estado/impacto/personas | 404, 422 |
| `POST /incidentes/{id}/sincronizar-legado` | enviar al heredado simulado | 502 |

## Pruebas
```
pytest --cov=app
```

## Datos de prueba, carga y perfilado
```
python scripts/seed.py 2000        # siembra la BD de DATABASE_URL
python scripts/loadtest.py         # carga a 10 y 50 hilos -> docs/carga_resultado.json
python scripts/profile_op.py       # cProfile -> docs/cprofile_resultado.txt
```

## Docker
```
docker build -t incidentes .
docker run -p 8000:8000 -e DATABASE_URL=... -e API_KEY=... incidentes
```


