from decimal import Decimal
from datetime import date
from django.views import View
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect

from ingresos.models import IngresoFijo, Ingreso
from gastos.models import GastoFijo, GastoGeneral
from deudas.models import Deuda
from cuentas_cobrar.models import CuentaPorCobrar


class ImportarExcelView(LoginRequiredMixin, View):
    template_name = 'importador/importar.html'

    def get(self, request):
        cats = ['Vivienda', 'Servicios Públicos', 'Alimentación', 'Transporte',
                'Salud', 'Educación', 'Entretenimiento', 'Deudas', 'Ahorro', 'Otros']
        return render(request, self.template_name, {'categorias': cats})

    def post(self, request):
        accion = request.POST.get('accion', 'preview')

        # ── Confirmar importación (datos en sesión) ──────────
        if accion == 'importar':
            datos = request.session.pop('importar_datos', None)
            if not datos:
                messages.error(request, 'Sesión expirada. Sube el archivo de nuevo.')
                return redirect('importador:importar')
            conteo = _ejecutar_importacion(request.user, datos)
            msgs = []
            if conteo['ingresos_fijos']:
                msgs.append(f"{conteo['ingresos_fijos']} ingreso(s) fijo(s)")
            if conteo['gastos_fijos']:
                msgs.append(f"{conteo['gastos_fijos']} gasto(s) fijo(s)")
            if conteo['deudas']:
                msgs.append(f"{conteo['deudas']} deuda(s)")
            if conteo['cuentas_cobrar']:
                msgs.append(f"{conteo['cuentas_cobrar']} cuenta(s) por cobrar")
            messages.success(request, f"✓ Importación exitosa: {', '.join(msgs) or '0 registros'}.")
            return redirect('tablero:dashboard')

        # ── Preview (primer paso: subir archivo) ─────────────
        archivo = request.FILES.get('archivo')
        if not archivo:
            messages.error(request, 'Selecciona un archivo Excel (.xlsx).')
            return render(request, self.template_name)

        if not archivo.name.lower().endswith(('.xlsx', '.xls')):
            messages.error(request, 'Solo se aceptan archivos .xlsx o .xls.')
            return render(request, self.template_name)

        try:
            from . import importar as mod
            datos = mod.parsear_excel(archivo)

            # Serializar para sesión (Decimal → str)
            datos_json = _serializar_datos(datos)
            request.session['importar_datos'] = datos_json

            total = sum(len(v) for k, v in datos.items() if k != 'errores')
            if total == 0:
                messages.warning(request, 'No se encontraron datos reconocibles en el archivo.')
                return render(request, self.template_name)

            return render(request, 'importador/importar_preview.html', {'datos': datos, 'total': total})

        except Exception as e:
            messages.error(request, f'Error al procesar el archivo: {e}')
            return render(request, self.template_name)


class DescargarPlantillaView(LoginRequiredMixin, View):
    def get(self, request):
        from . import importar as mod
        import io
        wb = mod.generar_plantilla()
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        response = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="plantilla_finanzas.xlsx"'
        return response


def _serializar_datos(datos):
    """Convierte Decimal a str para almacenar en sesión JSON."""
    resultado = {}
    for clave, lista in datos.items():
        resultado[clave] = []
        for item in lista:
            item_serial = {}
            for k, v in item.items():
                item_serial[k] = str(v) if isinstance(v, Decimal) else v
            resultado[clave].append(item_serial)
    return resultado


def _ejecutar_importacion(usuario, datos):
    conteo = {'ingresos_fijos': 0, 'gastos_fijos': 0, 'deudas': 0, 'cuentas_cobrar': 0}

    for item in datos.get('ingresos_fijos', []):
        IngresoFijo.objects.create(
            usuario=usuario,
            nombre=item['nombre'],
            monto=Decimal(item['monto']),
            dia_del_mes=int(item.get('dia_del_mes', 15)),
            activo=True,
        )
        conteo['ingresos_fijos'] += 1

    for item in datos.get('gastos_fijos', []):
        GastoFijo.objects.create(
            usuario=usuario,
            nombre=item['nombre'],
            monto=Decimal(item['monto']),
            dia_limite_pago=int(item.get('dia_limite_pago', 1)),
            categoria=item.get('categoria', 'otros'),
            activo=True,
        )
        conteo['gastos_fijos'] += 1

    for item in datos.get('deudas', []):
        Deuda.objects.create(
            usuario=usuario,
            entidad=item['entidad'],
            valor_total_a_pagar=Decimal(item['valor_total_a_pagar']),
            cuota_mensual=Decimal(item['cuota_mensual']),
            tasa_interes_anual=float(item.get('tasa_interes_anual', 0)),
            tasa_interes_mensual=float(item.get('tasa_interes_mensual', 0)),
            cuotas_pendientes=int(item.get('cuotas_pendientes', 12)),
            estado=True,
        )
        conteo['deudas'] += 1

    for item in datos.get('cuentas_cobrar', []):
        fecha = item.get('fecha_prestamo', date.today().isoformat())
        if isinstance(fecha, str):
            from datetime import datetime
            try:
                fecha = datetime.strptime(fecha, '%Y-%m-%d').date()
            except ValueError:
                fecha = date.today()
        CuentaPorCobrar.objects.create(
            usuario=usuario,
            deudor=item['deudor'],
            monto_prestado=Decimal(item['monto_prestado']),
            saldo_pendiente=Decimal(item['saldo_pendiente']),
            fecha_prestamo=fecha,
        )
        conteo['cuentas_cobrar'] += 1

    return conteo
