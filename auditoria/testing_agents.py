"""
Sistema Multi-Agente de Pruebas — trabajan en paralelo.

Arquitectura:
  AgenteJefePruebas (toma decisiones con IA)
    ├── AgenteBackend   [hilo 1] — prueba rutas HTTP, códigos, tiempos, seguridad
    └── AgenteFrontend  [hilo 2] — prueba HTML, elementos UI, assets, contenido
"""

import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any


# ═══════════════════════════════════════════════════════════════
# Resultado estándar para cada prueba individual
# ═══════════════════════════════════════════════════════════════

@dataclass
class ResultadoPrueba:
    nombre: str
    ok: bool
    detalle: str
    tiempo_ms: float = 0.0
    datos: dict = field(default_factory=dict)


class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    """Handler que intercepta redirects y los expone como HTTPError."""
    def http_error_301(self, req, fp, code, msg, headers):
        raise urllib.error.HTTPError(req.full_url, code, msg, headers, fp)
    http_error_302 = http_error_301
    http_error_303 = http_error_301
    http_error_307 = http_error_301
    http_error_308 = http_error_301


def _get(url: str, timeout: int = 10, seguir_redireccion: bool = True):
    """HTTP GET simple. Retorna (status_code, headers, body_text, tiempo_ms)."""
    if seguir_redireccion:
        opener = urllib.request.build_opener()
    else:
        opener = urllib.request.build_opener(_SinRedireccion())

    req = urllib.request.Request(url, headers={"User-Agent": "FinanzasTestAgent/1.0"})
    t0 = time.perf_counter()
    try:
        with opener.open(req, timeout=timeout) as resp:
            tiempo_ms = (time.perf_counter() - t0) * 1000
            body = resp.read(50_000).decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers), body, tiempo_ms
    except urllib.error.HTTPError as exc:
        tiempo_ms = (time.perf_counter() - t0) * 1000
        body = exc.read(10_000).decode("utf-8", errors="replace") if exc.fp else ""
        return exc.code, dict(exc.headers) if exc.headers else {}, body, tiempo_ms
    except urllib.error.URLError as exc:
        tiempo_ms = (time.perf_counter() - t0) * 1000
        raise ConnectionError(str(exc.reason)) from exc


# ═══════════════════════════════════════════════════════════════
# SUB-AGENTE BACKEND
# ═══════════════════════════════════════════════════════════════

class AgenteBackend:
    """
    Sub-agente 1: prueba la capa de servidor.
    Verifica rutas, códigos HTTP, redirecciones, tiempos y cabeceras de seguridad.
    """

    RUTAS_PROTEGIDAS = [
        "/", "/ingresos-fijos/", "/ingresos/", "/gastos-fijos/",
        "/gastos/", "/deudas/", "/ahorro/", "/inversiones/",
        "/cuentas-cobrar/", "/importar/",
    ]
    RUTAS_PUBLICAS = ["/login/", "/registro/"]

    def ejecutar(self, base_url: str) -> list[ResultadoPrueba]:
        resultados: list[ResultadoPrueba] = []
        resultados.append(self._prueba_conectividad(base_url))
        if not resultados[0].ok:
            return resultados
        resultados += self._prueba_rutas_publicas(base_url)
        resultados += self._prueba_rutas_protegidas(base_url)
        resultados.append(self._prueba_cabeceras_seguridad(base_url))
        resultados.append(self._prueba_ruta_inexistente(base_url))
        return resultados

    def _prueba_conectividad(self, base_url: str) -> ResultadoPrueba:
        try:
            status, _, _, ms = _get(base_url + "/login/", seguir_redireccion=True)
            return ResultadoPrueba(
                "Conectividad al servidor",
                ok=True,
                detalle=f"Servidor responde en {ms:.0f} ms (HTTP {status})",
                tiempo_ms=ms,
            )
        except ConnectionError as exc:
            return ResultadoPrueba(
                "Conectividad al servidor",
                ok=False,
                detalle=f"No se pudo conectar: {exc}",
            )

    def _prueba_rutas_publicas(self, base_url: str) -> list[ResultadoPrueba]:
        resultados = []
        for ruta in self.RUTAS_PUBLICAS:
            try:
                status, _, _, ms = _get(base_url + ruta, seguir_redireccion=True)
                ok = status == 200
                resultados.append(ResultadoPrueba(
                    f"Ruta pública {ruta}",
                    ok=ok,
                    detalle=f"HTTP {status} en {ms:.0f} ms" + ("" if ok else " — esperado 200"),
                    tiempo_ms=ms,
                    datos={"status": status},
                ))
            except Exception as exc:
                resultados.append(ResultadoPrueba(f"Ruta pública {ruta}", ok=False, detalle=str(exc)))
        return resultados

    def _prueba_rutas_protegidas(self, base_url: str) -> list[ResultadoPrueba]:
        resultados = []
        for ruta in self.RUTAS_PROTEGIDAS:
            try:
                status, headers, _, ms = _get(base_url + ruta, seguir_redireccion=False)
                # Sin sesión: debe ser 302 redirect a /login/
                redirige = status in (301, 302)
                destino = headers.get("Location", "")
                ok = redirige and "login" in destino
                resultados.append(ResultadoPrueba(
                    f"Protección de ruta {ruta}",
                    ok=ok,
                    detalle=(
                        f"HTTP {status} → {destino} en {ms:.0f} ms"
                        if redirige else
                        f"HTTP {status} en {ms:.0f} ms — esperado redirect a login"
                    ),
                    tiempo_ms=ms,
                    datos={"status": status, "location": destino},
                ))
            except Exception as exc:
                resultados.append(ResultadoPrueba(f"Protección {ruta}", ok=False, detalle=str(exc)))
        return resultados

    def _prueba_cabeceras_seguridad(self, base_url: str) -> ResultadoPrueba:
        try:
            _, headers, _, ms = _get(base_url + "/login/", seguir_redireccion=True)
            presentes = []
            ausentes = []
            for cab in ["X-Frame-Options", "X-Content-Type-Options", "Content-Type"]:
                (presentes if cab in headers else ausentes).append(cab)
            ok = len(ausentes) == 0
            detalle = (
                f"Cabeceras OK: {presentes}" if ok
                else f"Presentes: {presentes} | Ausentes: {ausentes}"
            )
            return ResultadoPrueba("Cabeceras de seguridad", ok=ok, detalle=detalle, tiempo_ms=ms)
        except Exception as exc:
            return ResultadoPrueba("Cabeceras de seguridad", ok=False, detalle=str(exc))

    def _prueba_ruta_inexistente(self, base_url: str) -> ResultadoPrueba:
        try:
            status, _, body, ms = _get(base_url + "/ruta-que-no-existe-404/", seguir_redireccion=True)
            ok = status == 404
            hay_traceback = "Traceback" in body or "Exception" in body
            detalle = f"HTTP {status} en {ms:.0f} ms"
            if not ok:
                detalle += f" — esperado 404"
            if hay_traceback:
                detalle += " ⚠️ traceback Django visible (DEBUG=True en producción es inseguro)"
            return ResultadoPrueba("Manejo 404", ok=ok, detalle=detalle, tiempo_ms=ms,
                                   datos={"traceback_visible": hay_traceback})
        except Exception as exc:
            return ResultadoPrueba("Manejo 404", ok=False, detalle=str(exc))


# ═══════════════════════════════════════════════════════════════
# SUB-AGENTE FRONTEND
# ═══════════════════════════════════════════════════════════════

class AgenteFrontend:
    """
    Sub-agente 2: prueba la capa de presentación.
    Verifica estructura HTML, formularios, elementos UI y ausencia de errores visibles.
    """

    def ejecutar(self, base_url: str) -> list[ResultadoPrueba]:
        resultados: list[ResultadoPrueba] = []
        try:
            _, _, html_login, ms = _get(base_url + "/login/")
        except ConnectionError as exc:
            return [ResultadoPrueba("Carga página login", ok=False, detalle=str(exc))]

        resultados.append(self._prueba_estructura_html(html_login, ms))
        resultados.append(self._prueba_formulario_login(html_login))
        resultados.append(self._prueba_sin_errores_visibles(html_login))
        resultados.append(self._prueba_assets_referenciados(html_login, base_url))
        resultados.append(self._prueba_meta_viewport(html_login))
        resultados.append(self._prueba_csrf(html_login))
        return resultados

    def _prueba_estructura_html(self, html: str, ms: float) -> ResultadoPrueba:
        checks = {
            "<!DOCTYPE": "<!DOCTYPE" in html[:50],
            "<html": "<html" in html,
            "<head": "<head" in html,
            "<body": "<body" in html,
            "<title": "<title" in html,
        }
        faltantes = [k for k, v in checks.items() if not v]
        ok = len(faltantes) == 0
        return ResultadoPrueba(
            "Estructura HTML base",
            ok=ok,
            detalle=(
                f"HTML válido cargado en {ms:.0f} ms"
                if ok else
                f"Faltan elementos: {faltantes}"
            ),
            tiempo_ms=ms,
        )

    def _prueba_formulario_login(self, html: str) -> ResultadoPrueba:
        checks = {
            "form": '<form' in html,
            "campo username": 'name="username"' in html or 'type="text"' in html,
            "campo password": 'type="password"' in html,
            "botón submit": 'type="submit"' in html or '<button' in html,
        }
        faltantes = [k for k, v in checks.items() if not v]
        ok = len(faltantes) == 0
        return ResultadoPrueba(
            "Formulario de login",
            ok=ok,
            detalle=(
                "Todos los campos del formulario presentes"
                if ok else
                f"Faltan: {faltantes}"
            ),
        )

    def _prueba_sin_errores_visibles(self, html: str) -> ResultadoPrueba:
        marcadores_error = [
            ("Traceback (most recent call last)", "Traceback de Python"),
            ("Server Error (500)", "Error 500"),
            ("OperationalError", "Error de BD"),
            ("TemplateDoesNotExist", "Template faltante"),
            ("ImproperlyConfigured", "Config incorrecta"),
        ]
        encontrados = [desc for patron, desc in marcadores_error if patron in html]
        ok = len(encontrados) == 0
        return ResultadoPrueba(
            "Sin errores visibles en pantalla",
            ok=ok,
            detalle=(
                "No hay errores de Django en la página"
                if ok else
                f"Errores detectados: {encontrados}"
            ),
        )

    def _prueba_assets_referenciados(self, html: str, base_url: str) -> ResultadoPrueba:
        import re
        # Buscar URLs de CSS y JS estáticos
        assets = re.findall(r'(?:href|src)=["\']([^"\']+\.(?:css|js))["\']', html)
        if not assets:
            return ResultadoPrueba(
                "Assets estáticos (CSS/JS)",
                ok=True,
                detalle="No hay assets referenciados (o están inline)",
            )
        errores = []
        for asset in assets[:5]:  # revisar hasta 5
            url = asset if asset.startswith("http") else base_url + asset
            try:
                status, _, _, _ = _get(url, timeout=5)
                if status != 200:
                    errores.append(f"{asset} → HTTP {status}")
            except Exception:
                errores.append(f"{asset} → sin respuesta")
        ok = len(errores) == 0
        return ResultadoPrueba(
            "Assets estáticos (CSS/JS)",
            ok=ok,
            detalle=(
                f"{len(assets)} asset(s) verificado(s), todos OK"
                if ok else
                f"Problemas: {errores}"
            ),
            datos={"total_assets": len(assets), "errores": errores},
        )

    def _prueba_meta_viewport(self, html: str) -> ResultadoPrueba:
        tiene_viewport = 'name="viewport"' in html or "name='viewport'" in html
        tiene_charset = "charset" in html.lower()
        ok = tiene_viewport and tiene_charset
        detalles = []
        if not tiene_viewport:
            detalles.append("falta meta viewport (no es responsive)")
        if not tiene_charset:
            detalles.append("falta charset (puede haber problemas de codificación)")
        return ResultadoPrueba(
            "Meta viewport y charset",
            ok=ok,
            detalle="Viewport y charset configurados" if ok else " | ".join(detalles),
        )

    def _prueba_csrf(self, html: str) -> ResultadoPrueba:
        tiene_csrf = "csrfmiddlewaretoken" in html
        return ResultadoPrueba(
            "Token CSRF en formulario",
            ok=tiene_csrf,
            detalle=(
                "Token CSRF presente — formularios protegidos contra ataques"
                if tiene_csrf else
                "⚠️ Token CSRF no encontrado — formulario vulnerable"
            ),
        )


# ═══════════════════════════════════════════════════════════════
# AGENTE JEFE DE PRUEBAS — Orquestador con IA
# ═══════════════════════════════════════════════════════════════

class AgenteJefePruebas:
    """
    Agente principal: lanza AgenteBackend y AgenteFrontend en paralelo,
    recopila todos los resultados y usa Groq (Llama 3.3 70B) para
    analizarlos y tomar decisiones sobre el estado del sistema.
    """

    def __init__(self, groq_api_key: str, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")
        self.agente_backend = AgenteBackend()
        self.agente_frontend = AgenteFrontend()
        self._groq_api_key = groq_api_key

    # ── Ejecución paralela ─────────────────────────────────────

    def ejecutar_auditoria(self) -> dict[str, Any]:
        """
        Lanza backend y frontend en hilos simultáneos.
        El agente jefe espera ambos resultados y luego decide.
        """
        resultado_backend: list[ResultadoPrueba] = []
        resultado_frontend: list[ResultadoPrueba] = []
        excepciones: dict[str, str] = {}

        def _run_backend():
            try:
                resultado_backend.extend(self.agente_backend.ejecutar(self.base_url))
            except Exception as exc:
                excepciones["backend"] = str(exc)

        def _run_frontend():
            try:
                resultado_frontend.extend(self.agente_frontend.ejecutar(self.base_url))
            except Exception as exc:
                excepciones["frontend"] = str(exc)

        print("⚙️  Lanzando agentes en paralelo...")
        t_inicio = time.perf_counter()

        hilo_backend = threading.Thread(target=_run_backend, name="AgenteBackend")
        hilo_frontend = threading.Thread(target=_run_frontend, name="AgenteFrontend")

        hilo_backend.start()
        hilo_frontend.start()

        hilo_backend.join()
        hilo_frontend.join()

        t_total = (time.perf_counter() - t_inicio) * 1000
        print(f"✅ Ambos agentes terminaron en {t_total:.0f} ms\n")

        return {
            "backend": resultado_backend,
            "frontend": resultado_frontend,
            "excepciones": excepciones,
            "tiempo_total_ms": t_total,
            "base_url": self.base_url,
        }

    # ── Decisión con IA (Groq) ─────────────────────────────────

    def analizar_con_ia(self, resultados: dict[str, Any]) -> str:
        """El agente jefe envía todos los resultados a Groq y retorna su decisión."""
        from tablero.agents import AgenteModelo
        modelo = AgenteModelo(self._groq_api_key)
        if not modelo.esta_disponible():
            return "⚠️ Sin clave de Groq — análisis IA no disponible."

        prompt = self._construir_prompt(resultados)
        return modelo.consultar(prompt, max_tokens=1500)

    def _construir_prompt(self, resultados: dict) -> str:
        def resumen_lista(pruebas: list[ResultadoPrueba]) -> str:
            lineas = []
            for p in pruebas:
                icono = "✅" if p.ok else "❌"
                linea = f"{icono} {p.nombre}: {p.detalle}"
                if p.tiempo_ms:
                    linea += f" ({p.tiempo_ms:.0f} ms)"
                lineas.append(linea)
            return "\n".join(lineas) if lineas else "Sin resultados"

        back = resultados["backend"]
        front = resultados["frontend"]
        total = len(back) + len(front)
        ok_count = sum(1 for p in back + front if p.ok)
        fallos = [p for p in back + front if not p.ok]

        fallos_txt = "\n".join(
            f"  ❌ [{('BACKEND' if p in back else 'FRONTEND')}] {p.nombre}: {p.detalle}"
            for p in fallos
        ) or "  Ninguno"

        pct = f"{ok_count/total*100:.0f}%" if total > 0 else "N/A"

        return f"""Eres el Agente Jefe de un sistema de pruebas automáticas para una aplicación web de finanzas personales (Django + Python).
Acabas de recibir los resultados de dos sub-agentes que trabajaron en PARALELO.

═══ RESULTADOS DEL AGENTE BACKEND ═══
{resumen_lista(back)}

═══ RESULTADOS DEL AGENTE FRONTEND ═══
{resumen_lista(front)}

═══ RESUMEN EJECUTIVO ═══
• URL auditada: {resultados['base_url']}
• Pruebas totales: {total}
• Aprobadas: {ok_count}/{total} ({pct})
• Tiempo total de auditoría: {resultados['tiempo_total_ms']:.0f} ms
• Fallos encontrados:
{fallos_txt}

Como Agente Jefe, proporciona en español:
1. **VEREDICTO** (una sola línea clara: SISTEMA OK / CON ADVERTENCIAS / CON FALLOS CRÍTICOS)
2. **DIAGNÓSTICO** (qué está bien y qué está mal, en 2-3 oraciones simples)
3. **ACCIONES REQUERIDAS** (lista de pasos concretos para corregir los fallos, ordenados por prioridad)
4. **DECISIÓN FINAL** (¿el sistema está listo para usar? ¿hay algo urgente que atender?)

Sé directo y técnico pero comprensible. Usa emojis para facilitar la lectura."""

    # ── Punto de entrada principal ─────────────────────────────

    def auditar(self, con_ia: bool = True) -> str:
        """
        Ejecuta la auditoría completa y retorna el reporte final del agente jefe.
        """
        resultados = self.ejecutar_auditoria()

        reporte = _formatear_reporte_local(resultados)

        if con_ia:
            print("🤖 Agente Jefe analizando resultados con Groq (Llama 3.3 70B)...\n")
            try:
                decision_ia = self.analizar_con_ia(resultados)
                reporte += "\n\n" + "═" * 60 + "\n"
                reporte += "DECISIÓN DEL AGENTE JEFE (análisis IA)\n"
                reporte += "═" * 60 + "\n"
                reporte += decision_ia
            except Exception as exc:
                reporte += f"\n\n⚠️ Agente Jefe IA no disponible: {exc}"

        return reporte


# ═══════════════════════════════════════════════════════════════
# Formateador de reporte local (sin IA)
# ═══════════════════════════════════════════════════════════════

def _formatear_reporte_local(resultados: dict) -> str:
    back: list[ResultadoPrueba] = resultados["backend"]
    front: list[ResultadoPrueba] = resultados["frontend"]
    todas = back + front
    ok_count = sum(1 for p in todas if p.ok)
    total = len(todas)

    pct_local = f" ({ok_count/total*100:.0f}%)" if total > 0 else ""
    lineas = [
        "═" * 60,
        f"AUDITORÍA MULTI-AGENTE — {resultados['base_url']}",
        f"Tiempo total: {resultados['tiempo_total_ms']:.0f} ms  |  "
        f"Resultado: {ok_count}/{total} pruebas OK{pct_local}",
        "═" * 60,
        "",
        "[ SUB-AGENTE BACKEND ]",
    ]
    for p in back:
        icono = "✅" if p.ok else "❌"
        ms = f"  ({p.tiempo_ms:.0f} ms)" if p.tiempo_ms else ""
        lineas.append(f"  {icono} {p.nombre}: {p.detalle}{ms}")

    lineas += ["", "[ SUB-AGENTE FRONTEND ]"]
    for p in front:
        icono = "✅" if p.ok else "❌"
        lineas.append(f"  {icono} {p.nombre}: {p.detalle}")

    fallos = [p for p in todas if not p.ok]
    if fallos:
        lineas += ["", "[ FALLOS DETECTADOS ]"]
        for p in fallos:
            origen = "BACKEND" if p in back else "FRONTEND"
            lineas.append(f"  ❌ [{origen}] {p.nombre}")
            lineas.append(f"     → {p.detalle}")

    if resultados.get("excepciones"):
        lineas += ["", "[ EXCEPCIONES ]"]
        for agente, msg in resultados["excepciones"].items():
            lineas.append(f"  💥 {agente}: {msg}")

    lineas.append("")
    return "\n".join(lineas)
