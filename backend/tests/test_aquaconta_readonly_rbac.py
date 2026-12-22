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
