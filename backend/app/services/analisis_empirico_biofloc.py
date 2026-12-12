"""Análisis empírico y explicable de aplicaciones Biofloc. Solo lectura; no crea dosis ni movimientos."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from sqlalchemy import text
from sqlalchemy.orm import Session

INSUMOS = {
    "melaza": ("melaza", "melaza"),
    "sal_marina": ("sal marina", "sal"),
    "probióticos": ("probiótico", "probiot"),
    "bicarbonato": ("bicarbonato", "bicarbonato"),
}


def analizar_aplicaciones_empiricas(db: Session, lote_id: int) -> dict:
    lote = db.execute(text("""
        SELECT id, codigo, fecha_siembra, cantidad_sembrada
        FROM lotes WHERE id = :lote_id
    """), {"lote_id": lote_id}).mappings().first()
    if not lote:
        return None

    solidos = db.execute(text("""
        SELECT fecha_hora, volumen_sedimentable, unidad
        FROM mediciones_biofloc WHERE lote_id = :lote_id
        ORDER BY fecha_hora DESC, id DESC
    """), {"lote_id": lote_id}).mappings().all()

    agua = db.execute(text("""
        SELECT m.fecha_hora, p.nombre AS parametro, p.unidad, m.valor
        FROM mediciones_agua m
        JOIN parametros_agua p ON p.id = m.parametro_id
        WHERE m.lote_id = :lote_id
        ORDER BY m.fecha_hora DESC, m.id DESC
    """), {"lote_id": lote_id}).mappings().all()

    aplicaciones = db.execute(text("""
        SELECT a.id, a.fecha_hora, a.cantidad, a.unidad,
               COALESCE(p.nombre, t.nombre) AS insumo,
               COALESCE(p.nombre, t.nombre) AS tipo
        FROM aplicaciones_biofloc a
        JOIN tipos_aplicacion_biofloc t ON t.id = a.tipo_aplicacion_id
        LEFT JOIN productos p ON p.id = a.producto_id
        WHERE a.lote_id = :lote_id
        ORDER BY a.fecha_hora
    """), {"lote_id": lote_id}).mappings().all()

    alimento = db.execute(text("""
        SELECT a.fecha_hora, a.cantidad, u.simbolo AS unidad, p.nombre AS producto
        FROM alimentaciones a
        JOIN productos p ON p.id = a.producto_id
        JOIN unidades u ON u.id = p.unidad_id
        WHERE a.lote_id = :lote_id
        ORDER BY a.fecha_hora
    """), {"lote_id": lote_id}).mappings().all()

    bio_ordenado = sorted(solidos, key=lambda x: x["fecha_hora"])
    agua_ordenada = sorted(agua, key=lambda x: x["fecha_hora"])

    def emparejar(evento, mediciones, clave):
        antes = [m for m in mediciones if m["fecha_hora"] <= evento["fecha_hora"]
                 and evento["fecha_hora"] - m["fecha_hora"] <= timedelta(hours=48)]
        despues = [m for m in mediciones if m["fecha_hora"] > evento["fecha_hora"]
                   and m["fecha_hora"] - evento["fecha_hora"] <= timedelta(hours=72)]
        if not antes or not despues:
            return None
        pre = max(antes, key=lambda m: m["fecha_hora"])
        post = min(despues, key=lambda m: m["fecha_hora"])
        if pre.get(clave) is None or post.get(clave) is None:
            return None
        return {
            "antes": float(pre[clave]), "despues": float(post[clave]),
            "cambio": round(float(post[clave]) - float(pre[clave]), 4),
            "fecha_antes": pre["fecha_hora"].isoformat(),
            "fecha_despues": post["fecha_hora"].isoformat(),
        }

    por_insumo = {}
    for key, (needle, _) in INSUMOS.items():
        eventos = [a for a in aplicaciones if needle in (a["insumo"] or "").lower()]
        totales_unidad = {}
        for evento in eventos:
            unidad = evento["unidad"] or "N/D"
            totales_unidad[unidad] = totales_unidad.get(unidad, 0) + float(evento["cantidad"] or 0)
        pares_solidos = []
        pares_agua = {}
        contexto_alimentacion = []
        for evento in eventos:
            par = emparejar(evento, bio_ordenado, "volumen_sedimentable")
            if par:
                pares_solidos.append(par)
            for nombre in {m["parametro"] for m in agua_ordenada}:
                grupo = [m for m in agua_ordenada if m["parametro"] == nombre]
                par_agua = emparejar(evento, grupo, "valor")
                if par_agua:
                    pares_agua.setdefault(nombre, []).append(par_agua)
            desde = evento["fecha_hora"] - timedelta(hours=48)
            hasta = evento["fecha_hora"] + timedelta(hours=72)
            previo = {}
            posterior = {}
            for registro in alimento:
                unidad = registro["unidad"] or "N/D"
                cantidad = float(registro["cantidad"] or 0)
                if desde <= registro["fecha_hora"] <= evento["fecha_hora"]:
                    previo[unidad] = previo.get(unidad, 0) + cantidad
                elif evento["fecha_hora"] < registro["fecha_hora"] <= hasta:
                    posterior[unidad] = posterior.get(unidad, 0) + cantidad
            contexto_alimentacion.append({"fecha_aplicacion": evento["fecha_hora"].isoformat(), "alimento_48h_antes_por_unidad": {u: round(v, 3) for u, v in previo.items()}, "alimento_72h_despues_por_unidad": {u: round(v, 3) for u, v in posterior.items()}})
        pares = len(pares_solidos)
        for lista in pares_agua.values():
            pares = max(pares, len(lista))
        por_insumo[key] = {
            "nombre": key.replace("_", " ").title(),
            "aplicaciones_registradas": len(eventos),
            "cantidades_por_unidad": {u: round(v, 4) for u, v in totales_unidad.items()},
            "cantidad_total": round(next(iter(totales_unidad.values())), 4) if len(totales_unidad) == 1 else None,
            "unidad": next(iter(totales_unidad)) if len(totales_unidad) == 1 else None,
            "primera_aplicacion": eventos[0]["fecha_hora"].isoformat() if eventos else None,
            "ultima_aplicacion": eventos[-1]["fecha_hora"].isoformat() if eventos else None,
            "pares_solidos_antes_despues": len(pares_solidos),
            "cambios_solidos": pares_solidos,
            "contexto_alimentacion": contexto_alimentacion,
            "pares_agua_antes_despues": {
                nombre: lista for nombre, lista in pares_agua.items()
            },
            "estado": "historial_descriptivo" if eventos else "sin_historial",
            "estimacion_dosis": None,
            "confianza": "no_validada",
            "motivo": (
                "Hay aplicaciones, pero las comparaciones observacionales no aíslan el efecto del insumo "
                "de cambios simultáneos en alimentación, agua y manejo. No se calcula una dosis."
                if eventos else "No hay aplicaciones registradas de este insumo en este lote."
            ),
        }

    latest_solids = solidos[0] if solidos else None
    latest_water = {}
    for row in agua:
        latest_water.setdefault(row["parametro"], {
            "valor": float(row["valor"]), "unidad": row["unidad"],
            "fecha": row["fecha_hora"].isoformat(),
        })

    feed_total = {}
    for row in alimento:
        unidad = row["unidad"] or "N/D"
        feed_total[unidad] = feed_total.get(unidad, 0) + float(row["cantidad"] or 0)

    # Una recomendación exige mediciones recientes; el promedio histórico nunca se convierte en dosis.
    ahora = datetime.now(ZoneInfo("America/Bogota"))

    def horas_desde(fecha):
        if fecha is None:
            return None
        fecha_aware = fecha.replace(tzinfo=ZoneInfo("UTC")) if fecha.tzinfo is None else fecha
        return max(0.0, (ahora - fecha_aware.astimezone(ZoneInfo("America/Bogota"))).total_seconds() / 3600)

    ultima_fecha_solidos = latest_solids["fecha_hora"] if latest_solids else None
    ultima_fecha_agua = max((r["fecha_hora"] for r in agua), default=None)
    edad_solidos_h = horas_desde(ultima_fecha_solidos)
    edad_agua_h = horas_desde(ultima_fecha_agua)
    solidos_vigentes = edad_solidos_h is not None and edad_solidos_h <= 24
    agua_vigente = edad_agua_h is not None and edad_agua_h <= 24
    mediciones_vigentes = solidos_vigentes and agua_vigente

    acciones = {
        "melaza": "No aumentes ni repitas una dosis por promedio histórico. Actualiza alimento suministrado, proteína del alimento, sólidos y calidad del agua; con esos datos se puede evaluar el aporte de carbono frente a la carga nitrogenada.",
        "bicarbonato": "No ajustes bicarbonato usando alcalinidad antigua. Registra alcalinidad y pH actuales y compara con el objetivo operativo configurado para el cultivo antes de calcular una corrección.",
        "sal_marina": "No agregues sal por rutina sin una medición actual de salinidad o cloruros y un objetivo operativo. Registra esos parámetros para poder calcular una diferencia real.",
        "probióticos": "No aumentes ni reduzcas la cantidad por repetición histórica. Compara las mediciones de agua y sólidos alrededor de aplicaciones aisladas; las aplicaciones simultáneas no permiten atribuirles una respuesta.",
    }
    for clave, datos in por_insumo.items():
        eventos = [a for a in aplicaciones if INSUMOS[clave][0] in (a["insumo"] or "").lower()]
        por_unidad = {}
        conteo_unidad = {}
        for evento in eventos:
            unidad = evento["unidad"] or "Unidad no registrada"
            por_unidad[unidad] = por_unidad.get(unidad, 0.0) + float(evento["cantidad"] or 0)
            conteo_unidad[unidad] = conteo_unidad.get(unidad, 0) + 1
        promedios = {
            unidad: round(total / conteo_unidad[unidad], 4)
            for unidad, total in por_unidad.items() if conteo_unidad[unidad]
        }
        ultimo = eventos[-1] if eventos else None
        datos["promedio_historico_por_aplicacion"] = promedios
        datos["ultima_cantidad"] = float(ultimo["cantidad"]) if ultimo and ultimo["cantidad"] is not None else None
        datos["ultima_unidad"] = ultimo["unidad"] if ultimo else None
        datos["recomendacion"] = {
            "estado": "mediciones_vencidas" if not mediciones_vigentes else ("sin_historial" if not eventos else "sin_dosis_validada"),
            "cantidad_sugerida": None,
            "unidad": ultimo["unidad"] if ultimo else None,
            "accion": (
                "Antes de decidir una aplicación, actualiza las mediciones: "
                + ("sólidos sedimentables" if not solidos_vigentes else "")
                + (" y " if not solidos_vigentes and not agua_vigente else "")
                + ("calidad del agua (pH, oxígeno, alcalinidad, amonio y nitrito)" if not agua_vigente else "")
                + ". Los registros actuales están vencidos para calcular una dosis de hoy."
                if not mediciones_vigentes else acciones[clave]
            ),
            "fundamento": (
                "No hay aplicaciones históricas de este insumo en el lote."
                if not eventos else
                f"Historial: {len(eventos)} aplicaciones; promedio observado por unidad: "
                + ", ".join(f"{valor} {unidad}" for unidad, valor in promedios.items())
                + ". Este promedio describe lo aplicado, no demuestra que sea una dosis eficaz."
            ),
        }

    bio = db.execute(text("""
        SELECT COUNT(*) AS mediciones, MIN(fecha_hora) AS primera, MAX(fecha_hora) AS ultima
        FROM mediciones_biofloc WHERE lote_id = :lote_id
    """), {"lote_id": lote_id}).mappings().one()
    # Reutiliza los indicadores oficiales del ERP para biomasa y población.
    from app.services.analisis_service import analizar_lote
    analisis_lote = analizar_lote(db, lote_id)
    indicadores = analisis_lote.indicadores

    return {
        "lote_id": lote["id"], "lote_codigo": lote["codigo"],
        "fecha_siembra": str(lote["fecha_siembra"]),
        "resumen": {
            "solidos_ultima_medicion": {
                "valor": float(latest_solids["volumen_sedimentable"]),
                "unidad": latest_solids["unidad"],
                "fecha": latest_solids["fecha_hora"].isoformat(),
            } if latest_solids else None,
            "mediciones_solidos": len(solidos),
            "mediciones_agua": len(agua),
            "mediciones_vigentes_para_recomendacion": mediciones_vigentes,
            "horas_desde_ultima_medicion_solidos": round(edad_solidos_h, 1) if edad_solidos_h is not None else None,
            "horas_desde_ultima_medicion_agua": round(edad_agua_h, 1) if edad_agua_h is not None else None,
            "ultima_medicion_agua": max((r["fecha_hora"] for r in agua), default=None).isoformat() if agua else None,
            "alimentacion_registrada_por_unidad": {
                k: round(v, 3) for k, v in feed_total.items()
            },
            "registros_alimentacion": len(alimento),
            "poblacion_estimada_peces": indicadores.poblacion_estimada,
            "peso_promedio_ultimo_g": float(indicadores.peso_promedio_g) if indicadores.peso_promedio_g is not None else None,
            "biomasa_estimada_kg": float(indicadores.biomasa_actual_kg) if indicadores.biomasa_actual_kg is not None else None,
        },
        "variables_agua_recientes": latest_water,
        "insumos": por_insumo,
        "reglas": {
            "metodo": "comparación observacional antes/después; ventana previa 48 h y posterior 72 h",
            "limitacion": "Asociación temporal no demuestra causalidad. Las aplicaciones cercanas entre sí y los cambios simultáneos de alimentación y manejo impiden atribuir el cambio a un solo insumo.",
            "siguiente_paso": "Registrar mediciones de agua y sólidos con fecha y hora cercanas a las aplicaciones para ampliar los pares antes/después.",
            "inventario_afectado": False,
            "historial_modificado": False,
        },
    }
