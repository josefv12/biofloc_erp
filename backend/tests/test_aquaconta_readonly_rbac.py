"""Regression tests for the AquaConta integration role in Biofloc routers.

The integration principal must be able to read the source data required by
AquaConta, but must never create or modify Biofloc records.
"""
from importlib import import_module
from types import SimpleNamespace

import pytest
from fastapi import HTTPException


class _FakeQuery:
    def __init__(self, role_name):
        self.role_name = role_name

    def filter(self, *_args, **_kwargs):
        return self

    def first(self):
        return SimpleNamespace(nombre=self.role_name)


class _FakeDB:
    def query(self, _model):
        return _FakeQuery("INTEGRACION_AQUACONTA")


_INTEGRATION_USER = SimpleNamespace(id=987, rol_id=654)
_DB = _FakeDB()


READ_CASES = [
    ("estanques", "listar_estanques", "obtener_estanque", "estanque_id"),
    ("biometrias", "listar_biometrias", "obtener_biometria", "biometria_id"),
    ("mortalidades", "listar_mortalidades", "obtener_mortalidad", "mortalidad_id"),
    ("mediciones_agua", "listar_mediciones_agua", "obtener_medicion_agua", "medicion_id"),
    ("mediciones_biofloc", "listar_mediciones_biofloc", "obtener_medicion_biofloc", "medicion_id"),
    ("categorias_inventario", "listar_categorias_inventario", "obtener_categoria_inventario", "categoria_id"),
    ("unidades", "listar_unidades", "obtener_unidad", "unidad_id"),
    ("tipos_movimiento_inventario", "listar_tipos_movimiento_inventario", "obtener_tipo_movimiento_inventario", "tipo_id"),
    ("referencias_produccion", "listar_referencias_produccion", "obtener_referencia_produccion", "referencia_id"),
]


@pytest.mark.parametrize(
    "module_name,list_service,detail_service,detail_id",
    READ_CASES,
)
def test_aquaconta_role_can_read_list_and_detail(
    monkeypatch, module_name, list_service, detail_service, detail_id
):
    module = import_module(f"app.routers.{module_name}")
    monkeypatch.setattr(module.svc, list_service, lambda *_args, **_kwargs: [])
    monkeypatch.setattr(module.svc, detail_service, lambda *_args, **_kwargs: {"id": 1})

    listed = module.listar(db=_DB, current_user=_INTEGRATION_USER)
    detail = module.obtener(**{detail_id: 1}, db=_DB, current_user=_INTEGRATION_USER)

    assert listed == []
    assert detail == {"id": 1}


WRITE_CASES = [
    ("estanques", "crear", {"data": object()}),
    ("estanques", "actualizar", {"estanque_id": 1, "data": object()}),
    ("biometrias", "crear", {"data": object()}),
    ("mortalidades", "crear", {"data": object()}),
    ("mediciones_agua", "crear", {"data": object()}),
    ("mediciones_biofloc", "crear", {"data": object()}),
    ("categorias_inventario", "crear", {"data": object()}),
    ("categorias_inventario", "actualizar", {"categoria_id": 1, "data": object()}),
    ("unidades", "crear", {"data": object()}),
    ("unidades", "actualizar", {"unidad_id": 1, "data": object()}),
    ("tipos_movimiento_inventario", "crear", {"data": object()}),
    ("tipos_movimiento_inventario", "actualizar", {"tipo_id": 1, "data": object()}),
    ("referencias_produccion", "crear", {"data": object()}),
    ("referencias_produccion", "actualizar", {"referencia_id": 1, "data": object()}),
]


@pytest.mark.parametrize("module_name,endpoint_name,kwargs", WRITE_CASES)
def test_aquaconta_role_is_rejected_from_every_write_endpoint(
    module_name, endpoint_name, kwargs
):
    module = import_module(f"app.routers.{module_name}")
    endpoint = getattr(module, endpoint_name)

    with pytest.raises(HTTPException) as exc:
        endpoint(**kwargs, db=_DB, current_user=_INTEGRATION_USER)

    assert exc.value.status_code == 403


# Endpoints consumed by the synchronization service, beyond the catalog routes.
SOURCE_READ_CASES = [
    ("lotes", "listar", "svc", "listar_lotes", {}),
    ("lotes", "costos", "module", "obtener_costos_lote", {"lote_id": 1}),
    ("lotes", "obtener", "svc", "obtener_lote", {"lote_id": 1}),
    ("acondicionamientos_biofloc_estanque", "listar", "svc", "listar_por_lote", {"lote_id": 1}),
    ("productos", "listar_stock", "svc", "listar_stock_productos", {}),
    ("categorias_gasto", "listar", "svc", "listar_categorias_gasto", {}),
    ("alimentaciones", "listar", "svc", "listar_alimentaciones", {}),
    ("aplicaciones_biofloc", "listar", "svc", "listar_aplicaciones_biofloc", {}),
    ("compras", "listar", "svc", "listar_compras", {}),
    ("movimientos_inventario", "listar", "svc", "listar_movimientos_inventario", {}),
    ("gastos", "listar", "svc", "listar_gastos", {}),
    ("cosechas", "listar", "svc", "listar_cosechas", {}),
    ("ventas", "listar", "svc", "listar_ventas", {}),
]


@pytest.mark.parametrize(
    "module_name,endpoint_name,target,service_name,kwargs",
    SOURCE_READ_CASES,
)
def test_aquaconta_role_can_read_every_sync_source_endpoint(
    monkeypatch, module_name, endpoint_name, target, service_name, kwargs
):
    module = import_module(f"app.routers.{module_name}")
    owner = module if target == "module" else module.svc
    monkeypatch.setattr(owner, service_name, lambda *_args, **_kwargs: [])
    endpoint = getattr(module, endpoint_name)

    result = endpoint(**kwargs, db=_DB, current_user=_INTEGRATION_USER)

    assert result == []


SOURCE_WRITE_CASES = [
    ("acondicionamientos_biofloc_estanque", "crear", {"data": object()}),
    ("lotes", "crear", {"data": object()}),
    ("lotes", "actualizar", {"lote_id": 1, "data": object()}),
    ("lotes", "registrar_siembra", {"lote_id": 1, "data": object()}),
    ("productos", "crear", {"data": object()}),
    ("productos", "actualizar", {"producto_id": 1, "data": object()}),
    ("categorias_gasto", "crear", {"data": object()}),
    ("categorias_gasto", "actualizar", {"categoria_id": 1, "data": object()}),
    ("alimentaciones", "crear", {"data": object()}),
    ("aplicaciones_biofloc", "crear", {"data": object()}),
    ("compras", "crear", {"data": object()}),
    ("compras", "editar", {"compra_id": 1, "data": object()}),
    ("movimientos_inventario", "crear", {"data": object()}),
    ("gastos", "crear", {"data": object()}),
    ("cosechas", "crear", {"data": object()}),
    ("ventas", "crear", {"data": object()}),
]


@pytest.mark.parametrize("module_name,endpoint_name,kwargs", SOURCE_WRITE_CASES)
def test_aquaconta_role_cannot_write_any_synced_source_endpoint(
    module_name, endpoint_name, kwargs
):
    module = import_module(f"app.routers.{module_name}")
    endpoint = getattr(module, endpoint_name)

    with pytest.raises(HTTPException) as exc:
        endpoint(**kwargs, db=_DB, current_user=_INTEGRATION_USER)

    assert exc.value.status_code == 403


def test_startup_provisioning_rotates_existing_aquaconta_password(monkeypatch):
    from types import SimpleNamespace
    import app.main as main

    role = SimpleNamespace(id=3)
    user = SimpleNamespace(
        id=8, rol_id=3, activo=True, password_hash="old-hash", nombre="Old name"
    )

    class Query:
        def __init__(self, value):
            self.value = value

        def filter(self, *_args, **_kwargs):
            return self

        def first(self):
            return self.value

    class Session:
        def query(self, model):
            return Query(role if model is main.Rol else user)

        def commit(self):
            pass

        def rollback(self):
            pass

        def close(self):
            pass

    session = Session()
    monkeypatch.setattr(main, "SessionLocal", lambda: session)
    monkeypatch.setattr(
        main,
        "settings",
        SimpleNamespace(
            aquaconta_integration_email="aquaconta-staging@example.test",
            aquaconta_integration_password="new-strong-secret-value-1234567890",
            aquaconta_integration_name="AquaConta Staging",
        ),
    )
    monkeypatch.setattr(main, "verify_password", lambda _plain, _hashed: False)
    monkeypatch.setattr(main, "get_password_hash", lambda _plain: "new-hash")

    main.provision_aquaconta_integration_account()

    assert user.password_hash == "new-hash"
    assert user.nombre == "AquaConta Staging"


def test_startup_provisioning_keeps_matching_aquaconta_password_hash(monkeypatch):
    from types import SimpleNamespace
    import app.main as main

    role = SimpleNamespace(id=3)
    user = SimpleNamespace(
        id=8, rol_id=3, activo=True, password_hash="matching-hash", nombre="Old name"
    )

    class Query:
        def __init__(self, value):
            self.value = value

        def filter(self, *_args, **_kwargs):
            return self

        def first(self):
            return self.value

    class Session:
        def query(self, model):
            return Query(role if model is main.Rol else user)

        def commit(self):
            pass

        def rollback(self):
            pass

        def close(self):
            pass

    session = Session()
    monkeypatch.setattr(main, "SessionLocal", lambda: session)
    monkeypatch.setattr(
        main,
        "settings",
        SimpleNamespace(
            aquaconta_integration_email="aquaconta-staging@example.test",
            aquaconta_integration_password="same-strong-secret-value-1234567890",
            aquaconta_integration_name="AquaConta Staging",
        ),
    )
    monkeypatch.setattr(main, "verify_password", lambda _plain, _hashed: True)
    monkeypatch.setattr(
        main, "get_password_hash", lambda _plain: pytest.fail("Hash should not be replaced")
    )

    main.provision_aquaconta_integration_account()

    assert user.password_hash == "matching-hash"
    assert user.nombre == "AquaConta Staging"
