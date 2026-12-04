# Devinote

API REST de **notas colaborativas** construida con **FastAPI**, **SQLModel** y **PostgreSQL**. Permite crear notas, organizarlas con etiquetas y compartirlas con otros usuarios con permisos de **lectura** o **edición**, ya sea nota por nota o de forma masiva a través de una etiqueta.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.162-009688?logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-0.0.48-4B8BBE)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/Auth-JWT-000000?logo=jsonwebtokens&logoColor=white)

---

## Características

- **Autenticación JWT** con flujo OAuth2 Password (compatible con el botón *Authorize* de Swagger UI).
- **Hash de contraseñas con Argon2** mediante `pwdlib`.
- **CRUD de notas** con título, contenido y color.
- **Etiquetas por usuario**, con restricción de unicidad `(nombre, propietario)`.
- **Compartición flexible**:
  - Compartir una nota directamente con otro usuario.
  - Compartir una etiqueta: todos los usuarios con acceso a ella ven sus notas.
  - Roles **`read`** y **`edit`** por cada compartición.
- **Control de acceso centralizado**: el propietario siempre tiene acceso; el resto se resuelve combinando comparticiones directas y comparticiones por etiqueta.
- **Arquitectura en capas** (routers → services → repositories → models) que separa HTTP, lógica de negocio y persistencia.
- **Documentación interactiva** generada automáticamente en `/docs` (Swagger UI) y `/redoc`.
- Compatible con **SQLite** para desarrollo local y **PostgreSQL** en producción.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente] -->|HTTP + JWT| R[API Routers]
    R --> D[Dependencies<br/>auth · DB session]
    D --> S[Services<br/>reglas de negocio y permisos]
    S --> P[Repositories<br/>acceso a datos]
    P --> M[(Base de datos<br/>SQLModel / SQLAlchemy)]
```

```text
app/
├── api/
│   ├── deps.py              # Sesión de BD y usuario autenticado
│   └── routers/             # Endpoints: auth, notes, labels, shares
├── core/
│   ├── config.py            # Settings con pydantic-settings
│   ├── db.py                # Engine y sesión de SQLModel
│   └── security.py          # Hash de contraseñas y JWT
├── models/                  # Entidades y DTOs (SQLModel)
├── repositories/            # Consultas y persistencia
├── services/                # Lógica de negocio y autorización
└── main.py                  # Composición de la aplicación
```

## Modelo de datos

```mermaid
erDiagram
    USER ||--o{ NOTE : posee
    USER ||--o{ LABEL : crea
    NOTE ||--o{ NOTE_LABEL_LINK : etiquetada
    LABEL ||--o{ NOTE_LABEL_LINK : agrupa
    USER ||--o{ NOTE_SHARE : recibe
    NOTE ||--o{ NOTE_SHARE : compartida
    USER ||--o{ LABEL_SHARE : recibe
    LABEL ||--o{ LABEL_SHARE : compartida

    USER {
        int id PK
        string email UK
        string full_name
        string hashed_password
    }
    NOTE {
        int id PK
        string title
        string content
        string color
        int owner_id FK
    }
    LABEL {
        int id PK
        string name
        int owner_id FK
    }
    NOTE_LABEL_LINK {
        int id PK
        int note_id FK
        int label_id FK
    }
    NOTE_SHARE {
        int id PK
        int note_id FK
        int user_id FK
        string role
    }
    LABEL_SHARE {
        int id PK
        int label_id FK
        int user_id FK
        string role
    }
```

## API

Todos los endpoints están bajo el prefijo `/api/v1`.

| Método | Ruta | Descripción | Auth |
| --- | --- | --- | --- |
| `POST` | `/auth/register` | Registrar un usuario | No |
| `POST` | `/auth/login` | Obtener token (email y contraseña) | No |
| `POST` | `/auth/token` | Obtener token (formulario OAuth2) | No |
| `GET` | `/notes/` | Listar notas propias y compartidas | Sí |
| `POST` | `/notes/` | Crear una nota | Sí |
| `PATCH` | `/notes/{note_id}` | Actualizar una nota | Sí |
| `DELETE` | `/notes/{note_id}` | Eliminar una nota (solo propietario) | Sí |
| `GET` | `/labels/` | Listar etiquetas propias | Sí |
| `POST` | `/labels/` | Crear una etiqueta | Sí |
| `DELETE` | `/labels/{label_id}` | Eliminar una etiqueta (solo propietario) | Sí |
| `POST` | `/shares/notes/{note_id}` | Compartir una nota | Sí |
| `DELETE` | `/shares/notes/{note_id}` | Revocar acceso a una nota | Sí |
| `POST` | `/shares/labels/{label_id}` | Compartir una etiqueta | Sí |
| `DELETE` | `/shares/labels/{label_id}` | Revocar acceso a una etiqueta | Sí |

### Ejemplo de uso

```bash
# 1. Registro
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","full_name":"Ana","password":"secret123"}'

# 2. Login
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login?email=user@example.com&password=secret123" \
  | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# 3. Crear una nota
curl -X POST http://localhost:8000/api/v1/notes/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Mi primera nota","content":"Hola mundo"}'
```

## Puesta en marcha

### Requisitos

- Python 3.12 o superior
- PostgreSQL (opcional; también funciona con SQLite)

### Instalación

```bash
git clone https://github.com/Linen220/devinote.git
cd devinote

python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### Configuración

Copia `.env.example` a `.env` y ajusta los valores:

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/devinote
JWT_SECRET=una-cadena-larga-y-aleatoria
JWT_ALGORITHM=HS256
JWT_EXPIRES_MIN=1440
PROJECT_NAME=Devinote
```

> Las tablas se crean automáticamente al iniciar la aplicación (`SQLModel.metadata.create_all`). El proyecto incluye el scaffolding de **Alembic** para migraciones versionadas.

### Ejecutar

```bash
uvicorn app.main:app --reload
```

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

## Stack técnico

| Área | Tecnología |
| --- | --- |
| Framework | FastAPI |
| ORM / modelos | SQLModel (SQLAlchemy + Pydantic) |
| Base de datos | PostgreSQL / SQLite |
| Autenticación | JWT (`python-jose`) + OAuth2 Password |
| Contraseñas | Argon2 (`pwdlib`) |
| Configuración | `pydantic-settings` + `python-dotenv` |
| Migraciones | Alembic |
| Observabilidad | Sentry SDK |

## Roadmap

- [ ] Configurar migraciones con Alembic (`target_metadata` y versión inicial).
- [ ] Tests unitarios e de integración con `pytest`.
- [ ] Paginación, búsqueda y filtrado de notas por etiqueta.
- [ ] Refresh tokens y revocación de sesiones.
- [ ] Dockerfile y `docker-compose` para levantar API + PostgreSQL.
- [ ] Rate limiting y logging estructurado.

## Autor

**Fernando Rondón** — [@Linen220](https://github.com/Linen220)
