from decimal import Decimal
from pydantic import BaseModel, Field


class CostoLoteDetalle(BaseModel):
    fecha: str
    categoria: str
    concepto: str
    cantidad: Decimal | None = Field(None, max_digits=18, decimal_places=3)
    unidad: str | None = None
    costo_unitario: Decimal | None = Field(None, max_digits=18, decimal_places=2)
    costo_total: Decimal = Field(..., max_digits=18, decimal_places=2)
    referencia_tipo: str | None = None
    referencia_id: int | None = None


class ConciliacionBioflocItem(BaseModel):
    producto_id: int
    producto: str
    unidad: str | None = None
    cantidad_consumida: Decimal = Field(..., max_digits=18, decimal_places=4)
    cantidad_salida: Decimal = Field(..., max_digits=18, decimal_places=4)
    diferencia: Decimal = Field(..., max_digits=18, decimal_places=4)
    conciliado: bool


class CostosLoteOut(BaseModel):
    lote_id: int
    codigo: str
    estanque_id: int
    alevinos: Decimal = Field(..., max_digits=18, decimal_places=2)
    alimento: Decimal = Field(..., max_digits=18, decimal_places=2)
    biofloc_insumos: Decimal = Field(..., max_digits=18, decimal_places=2)
    otros_costos_directos: Decimal = Field(..., max_digits=18, decimal_places=2)
    costo_directo_lote: Decimal = Field(..., max_digits=18, decimal_places=2)
    costos_estanque_no_asignados: Decimal = Field(..., max_digits=18, decimal_places=2)
    kg_alimento_suministrado: Decimal = Field(..., max_digits=18, decimal_places=3)
    peces_sembrados: int = 0
    costo_por_pez: Decimal | None = Field(None, max_digits=18, decimal_places=2)
    kg_cosechados: Decimal = Field(..., max_digits=18, decimal_places=3)
    costo_por_kg: Decimal | None = Field(None, max_digits=18, decimal_places=2)
    ventas: Decimal = Field(..., max_digits=18, decimal_places=2)
    kg_vendidos: Decimal = Field(..., max_digits=18, decimal_places=3)
    costo_ventas_estimado: Decimal = Field(..., max_digits=18, decimal_places=2)
    utilidad_bruta_estimada: Decimal | None = Field(None, max_digits=18, decimal_places=2)
    margen_bruto_estimado_pct: Decimal | None = Field(None, max_digits=8, decimal_places=2)
    detalle: list[CostoLoteDetalle] = Field(default_factory=list)
    conciliacion_biofloc: list[ConciliacionBioflocItem] = Field(default_factory=list)
