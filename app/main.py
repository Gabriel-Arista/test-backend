import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import cuentas, transacciones, reportes

load_dotenv()

app = FastAPI(title="Sistema Contable API", version="1.0.0")

# Configure CORS from environment or default dev origins
default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

raw_origins = os.getenv("CORS_ORIGINS")
if raw_origins:
    allow_origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
else:
    allow_origins = default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cuentas.router)
app.include_router(transacciones.router)
app.include_router(reportes.router)


@app.get("/")
def root():
    return {"mensaje": "Backend del sistema contable operativo"}


@app.on_event("startup")
def startup_event():
    # Optional: create tables on startup when CREATE_TABLES is true (useful for dev)
    create_tables = os.getenv("CREATE_TABLES", "false").lower() in ("1", "true", "yes")
    if create_tables:
        try:
            from app.database import engine, Base
            # ensure models are imported so metadata is populated
            import app.models  # noqa: F401
            Base.metadata.create_all(bind=engine)
        except Exception as exc:
            # Log the exception to stdout/stderr so Render logs show it
            print("Error creando tablas en startup:", exc)