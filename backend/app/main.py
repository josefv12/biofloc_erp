"""
Biofloc ERP V1 - Punto de entrada de la aplicación FastAPI
Docs y OpenAPI se controlan con APP_ENV / ENABLE_DOCS (F15.7).
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import get_db, SessionLocal
from app.core.security import get_password_hash, verify_password
from app.models.rol import Rol
from app.models.usuario import Usuario
from app.routers import (
    auth,
    estanques,
    lotes,
    biometrias,
    mortalidades,
    alimentaciones,
    cosechas,
    parametros_agua,
    referencias_agua,
    mediciones_agua,
    tipos_aplicacion_biofloc,
    mediciones_biofloc,
    aplicaciones_biofloc,
    acondicionamientos_biofloc_estanque,
    categorias_inventario,
    unidades,
    productos,
    tipos_movimiento_inventario,
    movimientos_inventario,
    compras,
    alertas,
    categorias_gasto,
    gastos,
    ventas,
    tipos_equipo,
    estados_equipo,
    equipos,
    tipos_mantenimiento,
    mantenimientos,
    fallas,
    eventos_energia,
    tipos_alarma,
    niveles_alarma,
    estados_alarma,
    alarmas,
    dashboard,
    reportes,
    analisis,
    referencias_produccion,
    especies,
    etapas_productivas,
    estados_lote,
    estados_estanque,
    referencias_biofloc,
    referencias_aplicacion_biofloc,
    usuarios,
    alimentacion_referencia,
)

settings = get_settings()
_docs = "/docs" if settings.docs_enabled else None
_redoc = "/redoc" if settings.docs_enabled else None
_openapi = "/openapi.json" if settings.docs_enabled else None

# --- Instancia de FastAPI ---
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Sistema ERP especializado para piscicultura de tilapia roja en sistema Biofloc.",
    docs_url=_docs,
    redoc_url=_redoc,
    openapi_url=_openapi,
)

# Frontend de producción desplegado en Vercel.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://biofloc-erp.vercel.app"],
    # Permite también URLs de preview del mismo proyecto Vercel, necesarias para PUT/OPTIONS.
    allow_origin_regex=r"https://biofloc-erp(?:-[a-z0-9-]+)?\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth")
app.include_router(estanques.router, prefix="/api/v1/estanques", tags=["Estanques"])
app.include_router(lotes.router, prefix="/api/v1/lotes", tags=["Lotes"])
app.include_router(biometrias.router, prefix="/api/v1/biometrias", tags=["Biometrías"])
app.include_router(mortalidades.router, prefix="/api/v1/mortalidades", tags=["Mortalidades"])
app.include_router(alimentaciones.router, prefix="/api/v1/alimentaciones", tags=["Alimentaciones"])
app.include_router(cosechas.router, prefix="/api/v1/cosechas", tags=["Cosechas"])
app.include_router(parametros_agua.router, prefix="/api/v1/parametros-agua", tags=["Parámetros Agua"])
app.include_router(referencias_agua.router, prefix="/api/v1/referencias-agua", tags=["Referencias Agua"])
app.include_router(mediciones_agua.router, prefix="/api/v1/mediciones-agua", tags=["Mediciones Agua"])
app.include_router(tipos_aplicacion_biofloc.router, prefix="/api/v1/tipos-aplicacion-biofloc", tags=["Tipos Aplicación Biofloc"])
app.include_router(mediciones_biofloc.router, prefix="/api/v1/mediciones-biofloc", tags=["Mediciones Biofloc"])
app.include_router(aplicaciones_biofloc.router, prefix="/api/v1/aplicaciones-biofloc", tags=["Aplicaciones Biofloc"])
app.include_router(acondicionamientos_biofloc_estanque.router, prefix="/api/v1/acondicionamientos-biofloc-estanque", tags=["Acondicionamiento Biofloc Estanque"])
app.include_router(categorias_inventario.router, prefix="/api/v1/categorias-inventario", tags=["Categorías Inventario"])
app.include_router(unidades.router, prefix="/api/v1/unidades", tags=["Unidades"])
app.include_router(productos.router, prefix="/api/v1/productos", tags=["Productos"])
app.include_router(tipos_movimiento_inventario.router, prefix="/api/v1/tipos-movimiento-inventario", tags=["Tipos Movimiento Inventario"])
app.include_router(movimientos_inventario.router, prefix="/api/v1/movimientos-inventario", tags=["Movimientos Inventario"])
app.include_router(compras.router, prefix="/api/v1/compras", tags=["Compras"])
app.include_router(alertas.router, prefix="/api/v1/alertas", tags=["Alarmas Inventario"])
app.include_router(categorias_gasto.router, prefix="/api/v1/categorias-gasto", tags=["Categorías Gasto"])
app.include_router(gastos.router, prefix="/api/v1/gastos", tags=["Gastos"])
app.include_router(ventas.router, prefix="/api/v1/ventas", tags=["Ventas"])
app.include_router(tipos_equipo.router, prefix="/api/v1/tipos-equipo", tags=["Tipos Equipo"])
app.include_router(estados_equipo.router, prefix="/api/v1/estados-equipo", tags=["Estados Equipo"])
app.include_router(equipos.router, prefix="/api/v1/equipos", tags=["Equipos"])
app.include_router(tipos_mantenimiento.router, prefix="/api/v1/tipos-mantenimiento", tags=["Tipos Mantenimiento"])
app.include_router(mantenimientos.router, prefix="/api/v1/mantenimientos", tags=["Mantenimientos"])
app.include_router(fallas.router, prefix="/api/v1/fallas", tags=["Fallas"])
app.include_router(eventos_energia.router, prefix="/api/v1/eventos-energia", tags=["Eventos Energía"])
app.include_router(tipos_alarma.router, prefix="/api/v1/tipos-alarma", tags=["Tipos Alarma"])
app.include_router(niveles_alarma.router, prefix="/api/v1/niveles-alarma", tags=["Niveles Alarma"])
app.include_router(estados_alarma.router, prefix="/api/v1/estados-alarma", tags=["Estados Alarma"])
app.include_router(alarmas.router, prefix="/api/v1/alarmas", tags=["Alarmas"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(reportes.router, prefix="/api/v1/reportes", tags=["Reportes"])
app.include_router(analisis.router, prefix="/api/v1/analisis", tags=["Análisis"])
app.include_router(referencias_produccion.router, prefix="/api/v1/referencias-produccion", tags=["Referencias Producción"])
app.include_router(especies.router, prefix="/api/v1/especies", tags=["Especies"])
app.include_router(etapas_productivas.router, prefix="/api/v1/etapas-productivas", tags=["Etapas Productivas"])
app.include_router(estados_lote.router, prefix="/api/v1/estados-lote", tags=["Estados Lote"])
app.include_router(estados_estanque.router, prefix="/api/v1/estados-estanque", tags=["Estados Estanque"])
app.include_router(referencias_biofloc.router, prefix="/api/v1/referencias-biofloc", tags=["Referencias Biofloc"])
app.include_router(referencias_aplicacion_biofloc.router, prefix="/api/v1/referencias-aplicacion-biofloc", tags=["Referencias Aplicación Biofloc"])
app.include_router(usuarios.router, prefix="/api/v1/usuarios", tags=["Usuarios"])
app.include_router(usuarios.roles_router, prefix="/api/v1/roles", tags=["Roles"])
app.include_router(
    alimentacion_referencia.router,
    prefix="/api/v1/referencias-alimentacion",
    tags=["Referencia Alimentación"],
)


# ---------------------------------------------------------------------------
# GET /
# ---------------------------------------------------------------------------
@app.get("/", tags=["Root"])
def root():
    """Redirige la raíz del backend al frontend de producción."""
    return RedirectResponse(
        url="https://biofloc-erp.vercel.app/",
        status_code=307,
    )


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------
@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """
    Verifica el estado de la API y la conectividad con PostgreSQL.

    Retorna:
    - api: siempre "ok" si la aplicación está en pie.
    - database: "ok" si la consulta de prueba tiene éxito, "unavailable" si falla.
    """
    db_status = "unavailable"

    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "unavailable"

    return {
        "api": "ok",
        "database": db_status,
    }


@app.on_event("startup")
def provision_aquaconta_integration_account():
    """Create the dedicated read-only AquaConta service account when configured."""
    email = (settings.aquaconta_integration_email or "").strip().lower()
    password = settings.aquaconta_integration_password or ""
    if not email and not password:
        return
    if not email or len(password) < 32:
        raise RuntimeError("AquaConta integration credentials are incomplete or too weak.")

    db = SessionLocal()
    try:
        role = db.query(Rol).filter(Rol.nombre == "INTEGRACION_AQUACONTA").first()
        if role is None:
            role = Rol(
                nombre="INTEGRACION_AQUACONTA",
                descripcion="Cuenta técnica de solo lectura para AquaConta",
                activo=True,
            )
            db.add(role)
            db.flush()

        user = db.query(Usuario).filter(Usuario.correo == email).first()
        if user is None:
            user = Usuario(
                nombre=settings.aquaconta_integration_name,
                correo=email,
                password_hash=get_password_hash(password),
                rol_id=role.id,
                activo=True,
            )
            db.add(user)
        elif user.rol_id != role.id or not user.activo:
            raise RuntimeError("Existing AquaConta integration account is inactive or has an unexpected role.")
        else:
            # Rotate the stored hash when the configured secret changes. This
            # keeps Render environment-variable rotation effective for an
            # already-provisioned technical account without changing its role.
            user.nombre = settings.aquaconta_integration_name
            if not user.password_hash or not verify_password(password, user.password_hash):
                user.password_hash = get_password_hash(password)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
