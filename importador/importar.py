"""
Importación de datos financieros desde Excel.
Soporta formato personalizado (secciones en múltiples columnas) y formato genérico por hojas.
"""
import openpyxl
from decimal import Decimal, InvalidOperation
from datetime import date


# ── Utilidades ────────────────────────────────────────────────

def _str(val):
    return str(val).strip() if val is not None else ''


def _upper(val):
    return _str(val).upper()


def _decimal(val):
    if val is None:
        return None
    try:
        if isinstance(val, str):
            clean = val.replace(',', '.').replace('$', '').replace(' ', '')
            if not clean or clean.startswith('='):
                return None
            val = clean
        f = float(val)
        return Decimal(str(f)) if f > 0 else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _float_pct(val):
    """Convierte tasa de interés a float de porcentaje anual."""
    if val is None:
        return 0.0
    try:
        if isinstance(val, str):
            if len(val) > 15 or '%' in val:
                return 0.0
            val = val.replace(',', '.').strip()
        f = float(val)
        if f <= 0:
            return 0.0
        # Si es decimal (ej. 0.2647) lo convierte a porcentaje
        return round(f * 100, 2) if f < 1 else round(f, 2)
    except (ValueError, TypeError):
        return 0.0


def _int_dia(val):
    try:
        n = int(float(str(val)))
        return n if 1 <= n <= 31 else None
    except (ValueError, TypeError):
        return None


CATEGORIAS = {
    'arriendo': 'vivienda', 'arrendamiento': 'vivienda',
    'administracion': 'vivienda', 'administración': 'vivienda',
    'servicios': 'servicios', 'agua': 'servicios', 'luz': 'servicios',
    'gas': 'servicios', 'internet': 'servicios', 'movistar': 'servicios',
    'tigo': 'servicios', 'claro': 'servicios', 'plan ': 'servicios',
    'plan de': 'servicios', 'telefon': 'servicios',
    'mercado': 'alimentacion', 'comida': 'alimentacion',
    'transporte': 'transporte', 'bus': 'transporte', 'taxi': 'transporte',
    'salud': 'salud', 'medic': 'salud', 'eps': 'salud',
    'educacion': 'educacion', 'educación': 'educacion',
    'colegio': 'educacion', 'universidad': 'educacion',
    'credito': 'deudas', 'crédito': 'deudas',
    'banco': 'deudas', 'prestamo': 'deudas',
    'xbox': 'entretenimiento', 'netflix': 'entretenimiento',
    'spotify': 'entretenimiento', 'disney': 'entretenimiento',
    'imprevisto': 'otros', 'inprevisto': 'otros',
}


def _categoria(nombre):
    nl = nombre.lower()
    for kw, cat in CATEGORIAS.items():
        if kw in nl:
            return cat
    return 'otros'


# ── Parser principal ──────────────────────────────────────────

def parsear_excel(archivo):
    wb = openpyxl.load_workbook(archivo, data_only=True)
    resultado = {
        'ingresos_fijos': [],
        'gastos_fijos': [],
        'deudas': [],
        'cuentas_cobrar': [],
        'errores': [],
    }

    for nombre_hoja in wb.sheetnames:
        ws = wb[nombre_hoja]
        filas = [list(row) for row in ws.iter_rows(values_only=True)]
        nombre_upper = nombre_hoja.upper()

        # Hojas con nombre explícito → formato genérico
        if 'INGRESO' in nombre_upper and 'FIJO' in nombre_upper:
            _leer_generica(filas, resultado['ingresos_fijos'], _mapear_ingreso_fijo)
        elif 'GASTO' in nombre_upper and 'FIJO' in nombre_upper:
            _leer_generica(filas, resultado['gastos_fijos'], _mapear_gasto_fijo)
        elif 'DEUDA' in nombre_upper:
            _leer_generica(filas, resultado['deudas'], _mapear_deuda)
        elif 'COBRAR' in nombre_upper or 'PRESTADA' in nombre_upper:
            _leer_generica(filas, resultado['cuentas_cobrar'], _mapear_cuenta_cobrar)
        else:
            # Formato libre: escanear celda por celda con posición de columna
            _escanear_por_celdas(filas, resultado)

    _deduplicar(resultado)
    return resultado


# ── Escáner de formato libre (celda por celda) ────────────────

def _escanear_por_celdas(filas, resultado):
    """
    Itera cada celda de la hoja. Al encontrar un keyword de sección,
    extrae los datos partiendo de esa misma columna hacia abajo.
    Esto evita confundir secciones paralelas (ej: deudas en col A, gastos en col H).
    """
    filas_procesadas_deuda = set()
    filas_procesadas_gastos = set()

    for i, fila in enumerate(filas):
        for col_idx, celda in enumerate(fila):
            cu = _upper(celda)

            # ── Cuentas por cobrar / Plata prestada ───────────
            if ('PLATA PRESTADA' in cu or
                    ('PRESTADA' in cu and 'DEUDA' not in cu and len(cu) < 30)):
                _extraer_cuentas_cobrar_desde(filas, i + 1, col_idx, resultado)

            # ── Pagos mensuales / Gastos fijos ────────────────
            elif 'PAGOS MENSUALES' in cu and i not in filas_procesadas_gastos:
                filas_procesadas_gastos.add(i)
                # Buscar encabezado ENTIDAD en la misma columna, filas siguientes
                for j in range(i + 1, min(i + 4, len(filas))):
                    if len(filas[j]) > col_idx and _upper(filas[j][col_idx]) == 'ENTIDAD':
                        _extraer_gastos_desde_col(filas, j + 1, col_idx, resultado)
                        break

            # ── Deudas ────────────────────────────────────────
            elif ('DEUDAS TOTALES' in cu or
                  ('DEUDA' in cu and 'ENTIDAD' not in cu and
                   'PLATA' not in cu and len(cu) < 30)) and i not in filas_procesadas_deuda:
                filas_procesadas_deuda.add(i)
                # Buscar encabezado ENTIDAD en la misma columna
                for j in range(i + 1, min(i + 4, len(filas))):
                    if len(filas[j]) > col_idx and _upper(filas[j][col_idx]) == 'ENTIDAD':
                        _extraer_deudas_desde_col(filas, j, col_idx, resultado)
                        break

            # ── Salario ───────────────────────────────────────
            # Detectar celda "SALARIO" que es una sección header (no la fila de dato)
            # La fila del dato tiene la misma celda = 'SALARIO' y col_idx+2 = monto
            elif cu == 'SALARIO' and col_idx < len(fila) - 2:
                # Buscar fila más abajo donde col_idx='SALARIO' y col_idx+2 es número
                for j in range(i + 1, min(i + 5, len(filas))):
                    fj = filas[j]
                    if len(fj) > col_idx + 2 and _upper(fj[col_idx]) == 'SALARIO':
                        monto = _decimal(fj[col_idx + 2])
                        if monto and monto > 0:
                            ya = any(_upper(r['nombre']) == 'SALARIO' for r in resultado['ingresos_fijos'])
                            if not ya:
                                resultado['ingresos_fijos'].append({
                                    'nombre': 'Salario',
                                    'monto': monto,
                                    'dia_del_mes': 15,
                                })
                        break  # Solo un salario por sección


def _extraer_cuentas_cobrar_desde(filas, inicio, col_nombre, resultado):
    for fila in filas[inicio:]:
        if len(fila) <= col_nombre or fila[col_nombre] is None:
            continue
        texto = ' '.join(_upper(c) for c in fila if c is not None)
        # Parar solo ante secciones de encabezado, no palabras dentro de nombres
        if 'DEUDAS TOTALES' in texto or 'ENTIDAD' == _upper(fila[col_nombre]) or 'TOTAL' == _upper(fila[col_nombre]):
            break
        nombre = _str(fila[col_nombre])
        monto = _decimal(fila[col_nombre + 1] if col_nombre + 1 < len(fila) else None)
        if nombre and monto and monto > 0:
            resultado['cuentas_cobrar'].append({
                'deudor': nombre,
                'monto_prestado': monto,
                'saldo_pendiente': monto,
                'fecha_prestamo': date.today().isoformat(),
            })


def _extraer_gastos_desde_col(filas, inicio, col_nombre, resultado):
    col_monto = col_nombre + 1
    col_dia = col_nombre + 2
    for fila in filas[inicio:]:
        if len(fila) <= col_nombre or fila[col_nombre] is None:
            continue
        nombre = _str(fila[col_nombre])
        if not nombre or nombre.upper() in ('TOTAL', 'ENTIDAD', ''):
            continue
        monto = _decimal(fila[col_monto] if col_monto < len(fila) else None)
        dia = _int_dia(fila[col_dia] if col_dia < len(fila) else None)
        if monto and monto > 0:
            resultado['gastos_fijos'].append({
                'nombre': nombre,
                'monto': monto,
                'dia_limite_pago': dia or 1,
                'categoria': _categoria(nombre),
            })


def _extraer_deudas_desde_col(filas, fila_header_idx, col_entidad, resultado):
    """Detecta las columnas leyendo la fila de encabezado."""
    header = [_upper(c) for c in filas[fila_header_idx]]

    # Mapear columnas a partir de col_entidad
    col = {'entidad': col_entidad}
    for idx in range(col_entidad + 1, len(header)):
        h = header[idx]
        if h == '' or h is None:
            continue
        if 'VALOR' in h and 'PAGAR' in h and 'valor' not in col:
            col['valor'] = idx
        elif 'ANUAL' in h and 'tasa_anual' not in col:
            col['tasa_anual'] = idx
        elif 'MENSUAL' in h and 'CUOTA' in h and 'cuota' not in col:
            col['cuota'] = idx
        elif 'MENSUAL' in h and 'INTERE' in h and 'tasa_mensual_txt' not in col:
            col['tasa_mensual_txt'] = idx  # texto largo, ignorado para cálculos

    for fila in filas[fila_header_idx + 1:]:
        if len(fila) <= col_entidad or fila[col_entidad] is None:
            continue
        entidad = _str(fila[col_entidad])
        if not entidad or entidad.upper() in ('TOTAL', 'ENTIDAD', ''):
            break
        valor = _decimal(fila[col.get('valor', -1)] if col.get('valor', -1) < len(fila) else None)
        tasa_a = _float_pct(fila[col.get('tasa_anual', -1)] if col.get('tasa_anual', -1) < len(fila) else None)
        cuota = _decimal(fila[col.get('cuota', -1)] if col.get('cuota', -1) < len(fila) else None)

        if entidad and (valor or cuota):
            resultado['deudas'].append({
                'entidad': entidad,
                'valor_total_a_pagar': valor or cuota or Decimal('0'),
                'cuota_mensual': cuota or Decimal('0'),
                'tasa_interes_anual': tasa_a,
                'tasa_interes_mensual': round(tasa_a / 12, 2),
                'cuotas_pendientes': 12,
            })


# ── Formato genérico por columnas ────────────────────────────

def _leer_generica(filas, lista, mapeador):
    for fila in filas[1:]:
        if not any(c is not None for c in fila):
            continue
        registro = mapeador(fila)
        if registro:
            lista.append(registro)


def _mapear_ingreso_fijo(fila):
    nombre = _str(fila[0] if fila else None)
    monto = _decimal(fila[1] if len(fila) > 1 else None)
    dia = _int_dia(fila[2] if len(fila) > 2 else None)
    if nombre and monto:
        return {'nombre': nombre, 'monto': monto, 'dia_del_mes': dia or 15}


def _mapear_gasto_fijo(fila):
    nombre = _str(fila[0] if fila else None)
    monto = _decimal(fila[1] if len(fila) > 1 else None)
    dia = _int_dia(fila[2] if len(fila) > 2 else None)
    cat = _str(fila[3] if len(fila) > 3 else None)
    if nombre and monto:
        return {'nombre': nombre, 'monto': monto, 'dia_limite_pago': dia or 1,
                'categoria': cat or _categoria(nombre)}


def _mapear_deuda(fila):
    entidad = _str(fila[0] if fila else None)
    valor = _decimal(fila[1] if len(fila) > 1 else None)
    tasa_a = _float_pct(fila[2] if len(fila) > 2 else None)
    cuota = _decimal(fila[3] if len(fila) > 3 else None)
    cuotas = _int_dia(fila[4] if len(fila) > 4 else None) or 12
    if entidad and valor:
        return {'entidad': entidad, 'valor_total_a_pagar': valor,
                'cuota_mensual': cuota or Decimal('0'),
                'tasa_interes_anual': tasa_a, 'tasa_interes_mensual': round(tasa_a / 12, 2),
                'cuotas_pendientes': cuotas}


def _mapear_cuenta_cobrar(fila):
    deudor = _str(fila[0] if fila else None)
    monto = _decimal(fila[1] if len(fila) > 1 else None)
    saldo = _decimal(fila[2] if len(fila) > 2 else None) or monto
    if deudor and monto:
        return {'deudor': deudor, 'monto_prestado': monto,
                'saldo_pendiente': saldo, 'fecha_prestamo': date.today().isoformat()}


# ── Deduplicación ─────────────────────────────────────────────

def _deduplicar(resultado):
    for clave, campo in [('ingresos_fijos', 'nombre'), ('gastos_fijos', 'nombre'),
                         ('cuentas_cobrar', 'deudor')]:
        vistos, limpios = set(), []
        for r in resultado[clave]:
            k = r[campo].upper()
            if k not in vistos:
                vistos.add(k)
                limpios.append(r)
        resultado[clave] = limpios

    vistos, limpios = set(), []
    for r in resultado['deudas']:
        k = (r['entidad'].upper(), str(r['cuota_mensual']))
        if k not in vistos:
            vistos.add(k)
            limpios.append(r)
    resultado['deudas'] = limpios


# ── Generador de plantilla Excel ─────────────────────────────

def generar_plantilla():
    wb = openpyxl.Workbook()
    hojas = [
        ('IngresosFijos',
         ['Nombre', 'Monto Mensual', 'Día del mes (1-28)'],
         [['Salario', 3500000, 15], ['Arriendo que me pagan', 500000, 1]]),
        ('GastosFijos',
         ['Nombre', 'Monto Mensual', 'Día límite pago', 'Categoría'],
         [['Arriendo', 800000, 5, 'vivienda'], ['Plan de datos', 80000, 20, 'servicios'],
          ['Servicios públicos', 180000, 7, 'servicios']]),
        ('Deudas',
         ['Entidad', 'Valor Total a Pagar', 'Tasa Anual (%)', 'Cuota Mensual', 'Cuotas Pendientes'],
         [['Banco de Bogotá', 7500000, 26.47, 350000, 24]]),
        ('CuentasCobrar',
         ['Deudor', 'Monto Prestado', 'Saldo Pendiente'],
         [['Nombre persona', 200000, 200000]]),
    ]
    ws_default = wb.active
    ws_default.title = hojas[0][0]
    _llenar_hoja(ws_default, *hojas[0][1:])
    for title, headers, ejemplos in hojas[1:]:
        _llenar_hoja(wb.create_sheet(title=title), headers, ejemplos)
    return wb


def _llenar_hoja(ws, headers, ejemplos):
    from openpyxl.styles import Font, PatternFill, Alignment
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
        cell.alignment = Alignment(horizontal='center')
        ws.column_dimensions[cell.column_letter].width = max(22, len(h) + 4)
    for row_i, row_data in enumerate(ejemplos, 2):
        for col, val in enumerate(row_data, 1):
            ws.cell(row=row_i, column=col, value=val)
