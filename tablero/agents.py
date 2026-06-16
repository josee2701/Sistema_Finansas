"""
Sistema Multi-Agente para el Consejero Financiero.

Arquitectura:
  AgenteJefe
    ├── AgenteModelo               (Sub-agente 1: llama a Groq - gratuito, Llama 3.3 70B)
    └── AgenteValidadorFinanciero  (Sub-agente 2: calcula métricas y valida recomendaciones)

Groq capa gratuita: 14 400 peticiones/día, sin tarjeta de crédito.
Obtén tu clave en: https://console.groq.com/
"""

import json
import logging
import urllib.error
import urllib.request

logger = logging.getLogger(__name__)

_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


# ═══════════════════════════════════════════════════════════════
# SUB-AGENTE 1 — Modelo IA
# ═══════════════════════════════════════════════════════════════

class AgenteModelo:
    """
    Sub-agente 1: habla exclusivamente con la API de IA (Groq).
    Usa Llama 3.3 70B — uno de los mejores modelos abiertos, gratis en Groq.
    No conoce nada de finanzas; solo envía prompts y devuelve texto.
    """

    MODELO = "llama-3.3-70b-versatile"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def esta_disponible(self) -> bool:
        return bool(self.api_key)

    def consultar(self, prompt: str, max_tokens: int = 1800) -> str:
        """Envía el prompt a Groq y retorna el texto generado."""
        payload = {
            "model": self.MODELO,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.65,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            _GROQ_URL,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "curl/8.0",
                "Accept": "*/*",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            logger.error("Groq HTTP %s: %s", exc.code, body)
            if exc.code == 429:
                raise RuntimeError(
                    "Límite de peticiones de Groq alcanzado. Espera un momento y vuelve a intentarlo. "
                    "(Límite gratis: 14 400 peticiones/día)"
                ) from exc
            if exc.code in (401, 403):
                raise RuntimeError(
                    "Clave de Groq inválida. Verifica GROQ_API_KEY en el archivo .env. "
                    "Obtén una clave gratuita en https://console.groq.com/"
                ) from exc
            raise RuntimeError(f"Error {exc.code} de Groq: {body[:200]}") from exc
        except Exception as exc:
            logger.error("Groq request failed: %s", exc)
            raise


# ═══════════════════════════════════════════════════════════════
# SUB-AGENTE 2 — Validador Financiero
# ═══════════════════════════════════════════════════════════════

class AgenteValidadorFinanciero:
    """
    Sub-agente 2: analiza los datos financieros con cálculos locales (sin IA),
    construye el prompt para el modelo y enriquece la respuesta con métricas reales.
    """

    # ── Paso A: calcular métricas ──────────────────────────────

    def calcular_metricas(
        self, resumen: dict, deudas: list, inversiones: list, metas: list
    ) -> dict:
        ingresos = float(resumen["total_ingresos"]) or 1.0
        total_cuotas = float(resumen["total_cuotas"])
        total_gastos = float(resumen["total_gastos"])
        gastos_totales = total_gastos + total_cuotas
        saldo = float(resumen["saldo_disponible"])

        ratio_gastos = gastos_totales / ingresos * 100
        carga_deuda = total_cuotas / ingresos * 100
        capacidad_ahorro = max(0.0, saldo / ingresos * 100)

        deuda_prioritaria = (
            max(deudas, key=lambda d: d.tasa_interes_mensual) if deudas else None
        )
        total_deuda_restante = sum(
            float(d.cuota_mensual) * d.cuotas_pendientes for d in deudas
        )

        total_invertido = sum(float(i.monto_inicial) for i in inversiones)
        total_valor_actual = sum(float(i.monto_actual) for i in inversiones)

        total_meta = sum(float(m.monto_meta) for m in metas)
        total_ahorrado_metas = sum(float(m.monto_actual) for m in metas)

        # Semáforo de salud
        if ratio_gastos < 70 and carga_deuda < 30 and saldo > 0:
            salud = "BUENA"
        elif ratio_gastos < 85 and carga_deuda < 40:
            salud = "REGULAR"
        else:
            salud = "CRITICA"

        # Meses de fondo de emergencia
        meses_emergencia = saldo / gastos_totales if gastos_totales > 0 and saldo > 0 else 0.0

        return {
            "ratio_gastos": ratio_gastos,
            "carga_deuda": carga_deuda,
            "capacidad_ahorro": capacidad_ahorro,
            "deuda_prioritaria": deuda_prioritaria,
            "total_deuda_restante": total_deuda_restante,
            "total_invertido": total_invertido,
            "total_valor_actual": total_valor_actual,
            "total_meta": total_meta,
            "total_ahorrado_metas": total_ahorrado_metas,
            "salud": salud,
            "meses_emergencia": meses_emergencia,
            "num_deudas": len(deudas),
        }

    # ── Paso B: construir el prompt ────────────────────────────

    def preparar_prompt(
        self, resumen: dict, metricas: dict, deudas: list, nombre: str
    ) -> str:
        if deudas:
            deudas_txt = "\n".join(
                f"  • {d.entidad}: ${float(d.cuota_mensual):,.0f}/mes | "
                f"tasa {d.tasa_interes_mensual:.2f}% mensual | "
                f"{d.cuotas_pendientes} cuotas restantes | "
                f"total: ${float(d.cuota_mensual) * d.cuotas_pendientes:,.0f}"
                for d in deudas
            )
        else:
            deudas_txt = "  • Sin deudas activas — excelente"

        emojis = {"BUENA": "🟢", "REGULAR": "🟡", "CRITICA": "🔴"}
        emoji = emojis.get(metricas["salud"], "⚪")
        gastos_totales = float(resumen["total_gastos"]) + float(resumen["total_cuotas"])

        return f"""Eres un asesor financiero personal que trabaja con {nombre}, cliente colombiano.
Tu tarea es dar consejos claros, concretos y en lenguaje sencillo (sin jerga financiera).

═══ SITUACIÓN FINANCIERA DEL MES ═══
{emoji} Salud general: {metricas['salud']}

Ingresos mensuales:      ${float(resumen['total_ingresos']):>12,.0f}
Gastos totales:         -${gastos_totales:>12,.0f}
  → Gastos fijos:       -${float(resumen['total_gastos_fijos']):>12,.0f}
  → Gastos variables:   -${float(resumen['total_gastos_variables']):>12,.0f}
  → Cuotas de deudas:   -${float(resumen['total_cuotas']):>12,.0f}
Saldo disponible:        ${float(resumen['saldo_disponible']):>12,.0f}

═══ INDICADORES CALCULADOS ═══
• Gastos vs Ingresos: {metricas['ratio_gastos']:.1f}% (recomendado: menos del 70%)
• Peso de deudas: {metricas['carga_deuda']:.1f}% del ingreso (recomendado: menos del 30%)
• Potencial de ahorro: {metricas['capacidad_ahorro']:.1f}% del ingreso disponible
• Fondo de emergencia actual: {metricas['meses_emergencia']:.1f} meses de gastos cubiertos
• Deuda total pendiente: ${metricas['total_deuda_restante']:,.0f}

═══ DEUDAS ACTIVAS ═══
{deudas_txt}

INSTRUCCIONES DE RESPUESTA (en español, con emojis):

1. 🩺 **DIAGNÓSTICO** — 2 oraciones sencillas sobre el estado financiero real
2. 🎯 **TOP 3 ACCIONES** — ordenadas de mayor a menor impacto, con montos exactos y pasos concretos
3. 💳 **PLAN DE DEUDAS** — si hay deudas: cuál pagar primero, cuánto extra destinar y por qué
4. 🏆 **META DEL MES** — una sola meta alcanzable y medible para el próximo mes

Reglas: usa palabras cotidianas, da cifras específicas en pesos colombianos, sé directo."""

    # ── Paso C: enriquecer el resultado con métricas locales ───

    def enriquecer_resultado(
        self, respuesta_ia: str, metricas: dict, resumen: dict
    ) -> str:
        emojis = {"BUENA": "🟢", "REGULAR": "🟡", "CRITICA": "🔴"}
        emoji = emojis.get(metricas["salud"], "⚪")

        lineas_extra = []
        if metricas["meses_emergencia"] > 0:
            lineas_extra.append(
                f"• Fondo de emergencia: **{metricas['meses_emergencia']:.1f} meses** de gastos cubiertos"
            )
        if metricas["total_invertido"] > 0:
            rendimiento = metricas["total_valor_actual"] - metricas["total_invertido"]
            pct = rendimiento / metricas["total_invertido"] * 100
            lineas_extra.append(
                f"• Inversiones: ${metricas['total_valor_actual']:,.0f} "
                f"(rendimiento: {pct:+.1f}%)"
            )
        if metricas["total_meta"] > 0:
            pct_metas = metricas["total_ahorrado_metas"] / metricas["total_meta"] * 100
            lineas_extra.append(
                f"• Metas de ahorro: {pct_metas:.1f}% completadas"
            )

        extras_txt = "\n".join(lineas_extra) if lineas_extra else ""

        encabezado = (
            "---\n"
            "### Análisis Multi-Agente — Finanzas Personales\n\n"
            f"{emoji} **Salud financiera: {metricas['salud']}**\n"
            f"• Gastos vs Ingresos: **{metricas['ratio_gastos']:.1f}%** "
            f"(ideal < 70%)\n"
            f"• Carga de deudas: **{metricas['carga_deuda']:.1f}%** del ingreso "
            f"(ideal < 30%)\n"
            f"• Capacidad de ahorro: **{metricas['capacidad_ahorro']:.1f}%** "
            f"disponible\n"
        )
        if extras_txt:
            encabezado += extras_txt + "\n"
        encabezado += "\n---\n\n"

        return encabezado + respuesta_ia


# ═══════════════════════════════════════════════════════════════
# AGENTE JEFE — Orquestador
# ═══════════════════════════════════════════════════════════════

class AgenteJefe:
    """
    Agente principal que coordina los dos sub-agentes:

    Flujo:
      1. AgenteValidadorFinanciero.calcular_metricas()  → métricas locales
      2. AgenteValidadorFinanciero.preparar_prompt()    → prompt estructurado
      3. AgenteModelo.consultar()                       → respuesta IA
      4. AgenteValidadorFinanciero.enriquecer_resultado()→ resultado final
    """

    def __init__(self, api_key: str):
        self.agente_modelo = AgenteModelo(api_key)
        self.agente_validador = AgenteValidadorFinanciero()

    def obtener_analisis(self, resumen: dict, usuario=None) -> str:
        from deudas.models import Deuda
        from inversiones.models import Inversion
        from ahorro.models import MetaAhorro

        qs_d = Deuda.objects.filter(estado=True)
        qs_i = Inversion.objects.all()
        qs_m = MetaAhorro.objects.all()

        if usuario and usuario.is_authenticated:
            qs_d = qs_d.filter(usuario=usuario)
            qs_i = qs_i.filter(usuario=usuario)
            qs_m = qs_m.filter(usuario=usuario)

        # Materializar querysets una sola vez para reusar
        deudas = list(qs_d)
        inversiones = list(qs_i)
        metas = list(qs_m)
        nombre = (usuario.get_full_name() or usuario.username) if usuario else "el usuario"

        # Paso 1 — métricas locales (sub-agente validador)
        metricas = self.agente_validador.calcular_metricas(resumen, deudas, inversiones, metas)

        # Paso 2 — prompt estructurado (sub-agente validador)
        prompt = self.agente_validador.preparar_prompt(resumen, metricas, deudas, nombre)

        # Paso 3 — llamada a la IA (sub-agente modelo)
        if not self.agente_modelo.esta_disponible():
            respuesta_ia = (
                "⚙️ **Activa el análisis IA configurando GROQ_API_KEY en el archivo .env**\n\n"
                "**Cómo obtener tu clave gratuita (sin tarjeta de crédito):**\n"
                "1. Ve a https://console.groq.com/\n"
                "2. Regístrate con tu email o Google\n"
                "3. Haz clic en **API Keys** → **Create API Key**\n"
                "4. Copia la clave y pégala en el archivo `.env` como `GROQ_API_KEY=...`\n"
                "5. Reinicia el servidor: `Ctrl+C` y luego `python manage.py runserver`"
            )
        else:
            try:
                respuesta_ia = self.agente_modelo.consultar(prompt)
            except Exception as exc:
                respuesta_ia = (
                    f"⚠️ El modelo IA no respondió en este momento.\n"
                    f"Detalle técnico: {exc}\n\n"
                    "Tus métricas financieras calculadas localmente están arriba."
                )

        # Paso 4 — enriquecimiento con métricas (sub-agente validador)
        return self.agente_validador.enriquecer_resultado(respuesta_ia, metricas, resumen)
