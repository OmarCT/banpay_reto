# Banpay Ghibli Users API

API REST para gestionar usuarios con roles y permitir el consumo de recursos de Studio Ghibli según el rol asociado.

## Características

- CRUD de usuarios con FastAPI y SQLAlchemy
- Validación de entrada con Pydantic
- Autenticación por API key en cabeceras
- Integración con la API pública de Studio Ghibli
- Preparada para despliegue en entornos de producción

## Arquitectura

- FastAPI para exposición de endpoints REST
- SQLAlchemy 2.x para persistencia relacional
- Pydantic para validación de esquemas y serialización
- SQLite por defecto para desarrollo; fácilmente reemplazable por PostgreSQL en producción
- Separación por capas: models, schemas, services, api

## Requisitos

- Python 3.12+
- pip

## Instalación

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Ejecución local

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints principales

### Crear usuario

```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: change-me' \
  -d '{"name":"Ada","email":"ada@example.com","role":"films"}'
```

### Listar usuarios

```bash
curl -X GET http://localhost:8000/api/v1/users/ \
  -H 'X-API-Key: change-me'
```

### Obtener usuario por id

```bash
curl -X GET http://localhost:8000/api/v1/users/{user_id} \
  -H 'X-API-Key: change-me'
```

### Actualizar usuario

```bash
curl -X PATCH http://localhost:8000/api/v1/users/{user_id} \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: change-me' \
  -d '{"name":"Ada Lovelace"}'
```

### Eliminar usuario

```bash
curl -X DELETE http://localhost:8000/api/v1/users/{user_id} \
  -H 'X-API-Key: change-me'
```

### Consumir recurso de Ghibli por rol

```bash
curl -X GET 'http://localhost:8000/api/v1/users/{user_id}/ghibli?resource=films' \
  -H 'X-API-Key: change-me'
```

## Seguridad y producción

- Usar variables de entorno reales en producción
- Sustituir SQLite por PostgreSQL o MySQL
- Configurar HTTPS, CORS y límites de tasa si se expone públicamente
- Guardar secretos en un gestor como Docker Secrets, Kubernetes Secrets o AWS Secrets Manager

## Pruebas

```bash
pytest -q
```

## Despliegue sugerido

- Docker + Docker Compose
- Gunicorn + Uvicorn workers
- Reverse proxy Nginx o Traefik
- Base de datos externa gestionada
