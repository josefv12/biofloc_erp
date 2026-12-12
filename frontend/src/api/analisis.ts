import { apiFetch } from "./client";
import type { AnalisisLote, ComparativoEstanques } from "../types/analisis";

export type RangoFechas = {
  fechaDesde?: string;
  fechaHasta?: string;
};

export function getAnalisisLote(loteId: number, rango: RangoFechas = {}): Promise<AnalisisLote> {
  const params = new URLSearchParams();
  if (rango.fechaDesde) {
    params.set("fecha_desde", rango.fechaDesde);
  }
  if (rango.fechaHasta) {
    params.set("fecha_hasta", rango.fechaHasta);
  }
  const query = params.toString();
  return apiFetch<AnalisisLote>(`/api/v1/analisis/lotes/${loteId}${query ? `?${query}` : ""}`);
}

export function getComparativoEstanques(
  soloActivos = true,
  options: { estanqueId?: number; incluirHistorial?: boolean } = {},
): Promise<ComparativoEstanques> {
  const params = new URLSearchParams({
    solo_activos: soloActivos ? "true" : "false",
  });
  if (options.estanqueId) params.set("estanque_id", String(options.estanqueId));
  if (options.incluirHistorial) params.set("incluir_historial", "true");
  return apiFetch<ComparativoEstanques>(`/api/v1/analisis/estanques?${params.toString()}`);
}


export type AnalisisEmpiricoBiofloc = {
  lote_id: number;
  lote_codigo: string;
  fecha_siembra: string;
  resumen: {
    solidos_ultima_medicion: { valor: number; unidad: string; fecha: string } | null;
    mediciones_solidos: number;
    mediciones_agua: number;
    ultima_medicion_agua: string | null;
    mediciones_vigentes_para_recomendacion: boolean;
    horas_desde_ultima_medicion_solidos: number | null;
    horas_desde_ultima_medicion_agua: number | null;
    alimentacion_registrada_por_unidad: Record<string, number>;
    registros_alimentacion: number;
    poblacion_estimada_peces: number;
    peso_promedio_ultimo_g: number | null;
    biomasa_estimada_kg: number | null;
  };
  variables_agua_recientes: Record<string, { valor: number; unidad: string; fecha: string }>;
  insumos: Record<string, {
    nombre: string;
    aplicaciones_registradas: number;
    cantidad_total: number | null;
    cantidades_por_unidad: Record<string, number>;
    unidad: string | null;
    primera_aplicacion: string | null;
    ultima_aplicacion: string | null;
    pares_solidos_antes_despues: number;
    cambios_solidos: Array<{ antes: number; despues: number; cambio: number; fecha_antes: string; fecha_despues: string }>;
    contexto_alimentacion: Array<{ fecha_aplicacion: string; alimento_48h_antes_por_unidad: Record<string, number>; alimento_72h_despues_por_unidad: Record<string, number> }>;
    pares_agua_antes_despues: Record<string, Array<{ antes: number; despues: number; cambio: number; fecha_antes: string; fecha_despues: string }>>;
    estado: string;
    estimacion_dosis: number | null;
    confianza: string;
    motivo: string;
    promedio_historico_por_aplicacion: Record<string, number>;
    ultima_cantidad: number | null;
    ultima_unidad: string | null;
    recomendacion: {
      estado: string;
      cantidad_sugerida: number | null;
      unidad: string | null;
      accion: string;
      fundamento: string;
    };
  }>;
  reglas: { metodo: string; limitacion: string; siguiente_paso: string; inventario_afectado: boolean; historial_modificado: boolean };
};

export function getAnalisisEmpiricoBiofloc(loteId: number): Promise<AnalisisEmpiricoBiofloc> {
  return apiFetch<AnalisisEmpiricoBiofloc>(`/api/v1/analisis/lotes/${loteId}/biofloc-empirico`);
}
