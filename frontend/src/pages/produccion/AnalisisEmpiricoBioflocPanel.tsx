import { useQuery } from "@tanstack/react-query";
import { getAnalisisEmpiricoBiofloc } from "../../api/analisis";
import { ErrorAlert } from "../../components/ErrorAlert";
import { LoadingState } from "../../components/LoadingState";
import { formatDateTime, formatNumber } from "../../utils/format";

function fecha(value: string | null): string {
  return value ? formatDateTime(value) : "Sin registro";
}

export function AnalisisEmpiricoBioflocPanel({ loteId }: { loteId: number }) {
  const query = useQuery({
    queryKey: ["analisis-empirico-biofloc", loteId],
    queryFn: () => getAnalisisEmpiricoBiofloc(loteId),
    refetchOnMount: "always",
  });

  if (query.isLoading) return <LoadingState label="Analizando historial Biofloc del lote…" />;
  if (query.isError || !query.data) {
    return <ErrorAlert message="No fue posible cargar el análisis empírico de Biofloc." />;
  }

  const data = query.data;
  const insumos = Object.entries(data.insumos);
  return (
    <section className="rounded-xl border border-[var(--bf-border)] bg-white p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="font-display text-lg font-semibold text-[var(--bf-ink)]">Análisis empírico de Biofloc</h2>
          <p className="mt-1 text-sm text-[var(--bf-muted)]">
            Lote {data.lote_codigo} · Basado en registros reales, sin fichas técnicas ni dosis semanales fijas
          </p>
        </div>
        <span className="rounded-full border border-[var(--bf-border)] px-3 py-1 text-xs text-[var(--bf-muted)]">
          Solo lectura
        </span>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Últimos sólidos</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">
            {data.resumen.solidos_ultima_medicion
              ? `${formatNumber(data.resumen.solidos_ultima_medicion.valor, { maximumFractionDigits: 2 })} ${data.resumen.solidos_ultima_medicion.unidad}`
              : "N/D"}
          </p>
          <p className="text-xs text-[var(--bf-muted)]">
            {fecha(data.resumen.solidos_ultima_medicion?.fecha ?? null)}
          </p>
        </div>
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Mediciones de sólidos</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">{data.resumen.mediciones_solidos}</p>
        </div>
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Mediciones de agua</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">{data.resumen.mediciones_agua}</p>
          <p className="text-xs text-[var(--bf-muted)]">Última: {fecha(data.resumen.ultima_medicion_agua)}</p>
        </div>
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Población estimada</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">{formatNumber(data.resumen.poblacion_estimada_peces, { maximumFractionDigits: 0 })} peces</p>
        </div>
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Biomasa estimada</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">{data.resumen.biomasa_estimada_kg == null ? "N/D" : `${formatNumber(data.resumen.biomasa_estimada_kg, { maximumFractionDigits: 3 })} kg`}</p>
          <p className="text-xs text-[var(--bf-muted)]">Peso promedio: {data.resumen.peso_promedio_ultimo_g == null ? "N/D" : `${formatNumber(data.resumen.peso_promedio_ultimo_g, { maximumFractionDigits: 2 })} g`}</p>
        </div>
        <div className="rounded-lg bg-[var(--bf-surface,#f7f9f8)] p-3">
          <p className="text-xs text-[var(--bf-muted)]">Registros de alimentación</p>
          <p className="mt-1 text-xl font-semibold text-[var(--bf-ink)]">{data.resumen.registros_alimentacion}</p>
          <p className="text-xs text-[var(--bf-muted)]">
            {Object.entries(data.resumen.alimentacion_registrada_por_unidad)
              .map(([unidad, total]) => `${formatNumber(total, { maximumFractionDigits: 3 })} ${unidad}`)
              .join(" · ") || "Sin totales"}
          </p>
        </div>
      </div>

      <div className="mt-5">
        <h3 className="mb-2 text-sm font-semibold text-[var(--bf-ink)]">Últimas variables de agua disponibles</h3>
        {Object.keys(data.variables_agua_recientes).length ? (
          <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {Object.entries(data.variables_agua_recientes).map(([nombre, item]) => (
              <div key={nombre} className="flex items-center justify-between gap-3 border-b border-[var(--bf-border)] py-2 text-sm">
                <span className="text-[var(--bf-muted)]">{nombre}</span>
                <span className="text-right font-medium text-[var(--bf-ink)]">
                  {formatNumber(item.valor, { maximumFractionDigits: 3 })} {item.unidad}
                  <span className="block text-xs font-normal text-[var(--bf-muted)]">{fecha(item.fecha)}</span>
                </span>
              </div>
            ))}
          </div>
        ) : <p className="text-sm text-[var(--bf-muted)]">No hay mediciones de agua registradas.</p>}
      </div>

      <div className="mt-5">
        <h3 className="mb-3 text-sm font-semibold text-[var(--bf-ink)]">Evaluación por insumo</h3>
        <div className="grid gap-3 lg:grid-cols-2">
          {insumos.map(([key, item]) => (
            <article key={key} className="rounded-lg border border-[var(--bf-border)] p-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="font-semibold text-[var(--bf-ink)]">{item.nombre}</h4>
                <span className="rounded-full border border-[var(--bf-border)] px-2 py-1 text-xs text-[var(--bf-muted)]">
                  {item.estado === "sin_historial" ? "Sin historial" : "Historial descriptivo"}
                </span>
              </div>
              <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
                <div>
                  <dt className="text-xs text-[var(--bf-muted)]">Aplicaciones</dt>
                  <dd className="font-medium">{item.aplicaciones_registradas}</dd>
                </div>
                <div>
                  <dt className="text-xs text-[var(--bf-muted)]">Cantidad acumulada</dt>
                  <dd className="font-medium">
                    {item.aplicaciones_registradas
                      ? Object.entries(item.cantidades_por_unidad)
                          .map(([unidad, total]) => `${formatNumber(total, { maximumFractionDigits: 4 })} ${unidad}`)
                          .join(" · ")
                      : "N/D"}
                  </dd>
                </div>
                <div>
                  <dt className="text-xs text-[var(--bf-muted)]">Pares sólidos antes/después</dt>
                  <dd className="font-medium">{item.pares_solidos_antes_despues}</dd>
                </div>
                <div>
                  <dt className="text-xs text-[var(--bf-muted)]">Dosis recomendada</dt>
                  <dd className="font-medium">No validada</dd>
                </div>
              </dl>
              <p className="mt-3 text-xs text-[var(--bf-muted)]">{item.motivo}</p>
              {item.contexto_alimentacion.length > 0 ? <p className="mt-2 text-xs text-[var(--bf-muted)]">Se contrastó también la alimentación registrada en las ventanas de 48 horas previas y 72 horas posteriores a cada aplicación.</p> : null}
              {item.cambios_solidos.length ? (
                <div className="mt-3 border-t border-[var(--bf-border)] pt-2">
                  <p className="mb-1 text-xs font-medium text-[var(--bf-muted)]">Cambios observados en sólidos (mL/L)</p>
                  {item.cambios_solidos.slice(-3).map((cambio, index) => (
                    <p key={`${cambio.fecha_antes}-${index}`} className="text-xs text-[var(--bf-ink)]">
                      {fecha(cambio.fecha_antes)} → {fecha(cambio.fecha_despues)}: {formatNumber(cambio.antes)} → {formatNumber(cambio.despues)} ({cambio.cambio > 0 ? "+" : ""}{formatNumber(cambio.cambio)})
                    </p>
                  ))}
                </div>
              ) : null}
            </article>
          ))}
        </div>
      </div>

      <p className="mt-4 rounded-lg border border-amber-300/50 bg-amber-50/50 px-3 py-2 text-xs text-amber-900">
        {data.reglas.limitacion} La comparación temporal es descriptiva: no demuestra causalidad ni autoriza una aplicación.
        {` ${data.reglas.siguiente_paso}`}
        Las recomendaciones no modifican el historial ni descuentan inventario.
      </p>
    </section>
  );
}
