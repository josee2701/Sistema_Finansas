# Sistema de Gestión Financiera Personal

Aplicación web monolítica construida con Django para centralizar y analizar tu situación financiera personal, con un sistema multi-agente de IA para consejos financieros y auditorías automáticas de calidad.

---

## Instalación rápida

```bash
# 1. Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
cp .env .env.local              # o editar .env directamente
# Completar SECRET_KEY y GROQ_API_KEY

# 4. Crear la base de datos
python manage.py migrate

# 5. Crear usuario administrador
python manage.py createsuperuser

# 6. Iniciar el servidor
python manage.py runserver
```

Abre el navegador en: **http://127.0.0.1:8000**

Panel de administración: **http://127.0.0.1:8000/admin**

---

## Variables de entorno (`.env`)

| Variable       | Descripción                                           | Requerida |
|----------------|-------------------------------------------------------|-----------|
| `SECRET_KEY`   | Clave secreta de Django (genera en djecrety.ir)       | Sí        |
| `DEBUG`        | `True` en desarrollo, `False` en producción           | No        |
| `ALLOWED_HOSTS`| Hosts permitidos separados por coma                   | No        |
| `GROQ_API_KEY` | Clave de Groq para el consejero IA (ver abajo)        | No*       |

> `*` Sin `GROQ_API_KEY` el sistema sigue funcionando; el consejero muestra las métricas locales sin el análisis IA.

**Obtener clave de Groq (gratis, sin tarjeta de crédito):**
1. Ve a https://console.groq.com/
2. Regístrate con email o Google
3. Clic en **API Keys** → **Create API Key**
4. Copia la clave y pégala en `.env` como `GROQ_API_KEY=gsk_...`
5. Límite gratuito: **14.400 peticiones/día** con Llama 3.3 70B

---

## Estructura del proyecto

```
finanzas_personales/
│
├── manage.py                    # Comando principal de Django
├── requirements.txt             # Dependencias Python
├── .env                         # Variables de entorno (no subir a Git)
├── db.sqlite3                   # Base de datos SQLite
│
├── finanzas/                    # Configuración del proyecto Django
│   ├── settings.py              # Ajustes globales (BD, apps, API keys)
│   ├── urls.py                  # Enrutador principal
│   └── wsgi.py                  # Punto de entrada WSGI
│
└── core/                        # App principal del sistema
    ├── models.py                # 8 modelos de datos
    ├── views.py                 # Vistas CRUD + Dashboard + IA
    ├── urls.py                  # URLs con namespace 'core'
    ├── forms.py                 # ModelForms con validación
    ├── admin.py                 # Panel /admin
    ├── services.py              # Cálculos financieros + entrada al agente IA
    ├── agents.py                # Sistema multi-agente consejero financiero
    ├── testing_agents.py        # Sistema multi-agente de auditoría/pruebas
    ├── importar.py              # Lectura de Excel y generación de plantilla
    ├── management/
    │   └── commands/
    │       └── auditar.py       # Comando: python manage.py auditar
    └── templates/core/
        ├── base.html            # Layout compartido (nav, mensajes, footer)
        ├── dashboard.html       # Página principal con métricas y gráfica
        ├── item_form.html       # Formulario genérico (crear/editar)
        ├── confirm_delete.html  # Confirmación de eliminación
        ├── login.html           # Página de inicio de sesión
        ├── registro.html        # Registro de nuevos usuarios
        ├── ingreso_fijo_list.html
        ├── ingreso_list.html
        ├── gasto_fijo_list.html
        ├── gasto_list.html
        ├── deuda_list.html
        ├── cuenta_cobrar_list.html
        ├── ahorro_list.html
        ├── inversion_list.html
        └── importar.html / importar_preview.html
```

---

## Modelos de datos

Todos los modelos tienen `usuario = ForeignKey(User)` y las vistas siempre filtran por `usuario=request.user`.

### Distinción clave — Fijo vs Variable

- **"Fijo"** (`IngresoFijo`, `GastoFijo`): recurrentes mensuales. Se definen una vez con campo `activo`. No tienen fecha de mes — aplican siempre que `activo=True`.
- **"Adicional/Variable"** (`Ingreso`, `GastoGeneral`): puntuales para un mes específico. Se filtran por mes/año.

| Modelo           | Campos clave                                                              |
|------------------|---------------------------------------------------------------------------|
| `IngresoFijo`    | nombre, monto, dia_del_mes, activo                                        |
| `Ingreso`        | origen, monto, fecha_ingreso                                              |
| `GastoFijo`      | nombre, monto, categoria, dia_limite_pago, activo                         |
| `GastoGeneral`   | nombre, monto, categoria, fecha_de_pago                                   |
| `Deuda`          | entidad, valor_total_a_pagar, cuota_mensual, cuotas_pendientes, estado    |
| `CuentaPorCobrar`| deudor, monto_prestado, saldo_pendiente, fecha_prestamo                   |
| `MetaAhorro`     | nombre, monto_meta, monto_actual, fecha_objetivo                          |
| `Inversion`      | nombre, tipo, monto_inicial, monto_actual, fecha_inicio                   |

### Fórmula del Saldo Disponible Real

```
Saldo = (IngresosFijos activos + IngresosAdicionales del mes)
      − (GastosFijos activos + GastosVariables del mes)
      − Cuotas de Deudas con estado=True
```

Si el saldo es negativo, el dashboard lo muestra en rojo.

---

## Páginas y URLs

| URL                              | Descripción                          |
|----------------------------------|--------------------------------------|
| `/`                              | Dashboard principal                  |
| `/login/` · `/logout/`           | Autenticación                        |
| `/registro/`                     | Registro de nuevo usuario            |
| `/ingresos-fijos/`               | Gestión de ingresos recurrentes      |
| `/ingresos/`                     | Gestión de ingresos adicionales      |
| `/gastos-fijos/`                 | Gestión de gastos recurrentes        |
| `/gastos/`                       | Gestión de gastos variables          |
| `/deudas/`                       | Gestión de deudas y créditos         |
| `/cuentas-cobrar/`               | Gestión de dinero prestado           |
| `/ahorro/`                       | Metas de ahorro                      |
| `/inversiones/`                  | Portafolio de inversiones            |
| `/importar/`                     | Importar datos desde Excel           |
| `/importar/plantilla/`           | Descargar plantilla Excel            |
| `/consejo-financiero/`           | POST — análisis IA (JSON)            |
| `/admin/`                        | Panel de administración Django       |

---

## Sistema Multi-Agente — Consejero Financiero

El consejero IA usa una arquitectura de tres agentes coordinados:

```
services.obtener_consejo_financiero()
        │
   AgenteJefe  (agents.py)
   ┌────────┴──────────────────┐
   │                           │
AgenteModelo          AgenteValidadorFinanciero
(llama a Groq IA)     (calcula métricas locales)
```

**Flujo de trabajo:**
1. `AgenteValidadorFinanciero` calcula métricas localmente (ratio de gastos, carga de deuda, semáforo BUENA/REGULAR/CRITICA, meses de fondo de emergencia)
2. `AgenteValidadorFinanciero` construye un prompt estructurado con los datos reales del usuario
3. `AgenteModelo` llama a **Groq (Llama 3.3 70B)** vía HTTP directo (sin SDK)
4. `AgenteValidadorFinanciero` enriquece la respuesta IA con las métricas calculadas localmente
5. El resultado se muestra en el dashboard sin recargar la página

**El sistema funciona incluso sin clave de Groq** — muestra las métricas locales calculadas matemáticamente.

---

## Sistema Multi-Agente — Auditoría de Calidad

Comando que lanza dos sub-agentes en **hilos paralelos** para auditar backend y frontend simultáneamente:

```bash
# Auditoría completa con análisis IA del Agente Jefe
python manage.py auditar

# Con URL diferente (ej: staging)
python manage.py auditar --url http://staging.ejemplo.com

# Solo pruebas locales sin llamar a Groq
python manage.py auditar --sin-ia
```

### Qué verifica cada sub-agente

| Sub-agente Backend (15 pruebas)         | Sub-agente Frontend (6 pruebas)       |
|-----------------------------------------|---------------------------------------|
| Conectividad al servidor                | Estructura HTML válida                |
| Rutas públicas responden HTTP 200       | Formulario de login con todos campos  |
| Rutas protegidas redirigen a login      | Sin errores Django visibles           |
| Cabeceras de seguridad presentes        | Assets CSS/JS accesibles              |
| Manejo correcto del error 404           | Meta viewport y charset configurados  |
|                                         | Token CSRF en formularios             |

Al terminar, el **Agente Jefe** analiza todos los resultados con Groq y emite un veredicto final: `SISTEMA OK`, `CON ADVERTENCIAS` o `CON FALLOS CRÍTICOS`.

---

## Importación de Excel

Descarga la plantilla desde `/importar/plantilla/` y llénala con tus datos. La importación tiene dos pasos: preview → confirmar.

El parser soporta dos formatos:
- **Hojas nombradas**: `IngresosFijos`, `GastosFijos`, `Deudas`, `CuentasCobrar`
- **Formato libre**: escanea el archivo buscando palabras clave (`SALARIO`, `PAGOS MENSUALES`, `DEUDAS TOTALES`, etc.)

---

## Comandos útiles

```bash
# Servidor de desarrollo
python manage.py runserver

# Auditoría multi-agente del sistema
python manage.py auditar
python manage.py auditar --sin-ia          # solo pruebas locales

# Migraciones
python manage.py makemigrations
python manage.py migrate

# Consola interactiva
python manage.py shell
# Ejemplo: from core.services import calcular_resumen_mensual; print(calcular_resumen_mensual(6, 2026))

# Crear superusuario
python manage.py createsuperuser
```

---

## Stack tecnológico

| Componente   | Tecnología            | Razón                                             |
|--------------|-----------------------|---------------------------------------------------|
| Backend      | Django 4.2 (LTS)      | Admin incluido, ORM robusto, ideal para CRUD      |
| Frontend     | Django Templates      | Simple, sin build tools, fácil de mantener        |
| CSS          | Tailwind CSS CDN      | Sin compilación, estilos inline comprensibles     |
| Base de datos| SQLite                | Sin servidor, un solo archivo `.db`               |
| IA Consejero | Groq — Llama 3.3 70B  | Gratis (14.400 req/día), rápido, sin tarjeta      |
| IA Auditor   | Groq — Llama 3.3 70B  | Misma clave, analiza resultados de pruebas        |
| Paralelismo  | Python `threading`    | Agentes backend y frontend corren simultáneamente |
