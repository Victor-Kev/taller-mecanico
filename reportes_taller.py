import os
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth
from Proyecto_programacion import VehiculoDAO, ReparacionDAO, RUTA_PROYECTO

CARPETA_REPORTES = RUTA_PROYECTO                      # aqui se guardan los PDF
LOGO = os.path.join(RUTA_PROYECTO, 'logo.png')    # opcional
AZUL = colors.HexColor('#1F4E9C')
GRIS = colors.HexColor('#E6E6E6')


'''
dibuja encabezado, tabla con salto de pagina automatico y numeracion
'''
class reporteTaller:
    def __init__(self, ruta, titulo, subtitulo=''):
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.c = canvas.Canvas(ruta, pagesize=letter)
        self.ancho, self.alto = letter
        self.margen = 40
        self.columnas = []
        self.y = 0
        self.encabezadoPagina()

    def encabezadoPagina(self):
        c = self.c
        if os.path.exists(LOGO):
            c.drawImage(LOGO, self.margen, 712, width=55, height=55,
                        preserveAspectRatio=True, mask='auto')

        c.setFillColor(colors.black)
        c.setFont('Helvetica', 8)
        c.drawRightString(self.ancho - self.margen, 775,
                          'Emitido: ' + datetime.now().strftime('%d/%m/%Y %H:%M'))

        c.setFont('Helvetica-Bold', 16)
        c.drawCentredString(self.ancho / 2, 745, 'TALLER MECÁNICO')
        c.setFont('Helvetica-Bold', 13)
        c.setFillColor(AZUL)
        c.drawCentredString(self.ancho / 2, 725, self.titulo)
        if self.subtitulo:
            c.setFont('Helvetica', 10)
            c.setFillColor(colors.black)
            c.drawCentredString(self.ancho / 2, 709, self.subtitulo)

        c.setStrokeColor(AZUL)
        c.setLineWidth(2)
        c.line(self.margen, 700, self.ancho - self.margen, 700)
        c.setFillColor(colors.black)
        self.y = 680

    def numerarPagina(self):
        self.c.setFont('Helvetica', 9)
        self.c.setFillColor(colors.black)
        self.c.drawCentredString(self.ancho / 2, 30, f'Página {self.c.getPageNumber()}')

    def nuevaPagina(self):
        self.numerarPagina()
        self.c.showPage()
        self.encabezadoPagina()
        if self.columnas:
            self.dibujarEncabezadoTabla()

    def recortar(self, texto, ancho, fuente, tam):
        # corta el texto si no cabe en la columna
        texto = str(texto)
        if stringWidth(texto, fuente, tam) <= ancho - 8:
            return texto
        while texto and stringWidth(texto + '...', fuente, tam) > ancho - 8:
            texto = texto[:-1]
        return texto + '...'

    def escribirCelda(self, texto, x, ancho, alineacion, fuente, tam):
        texto = self.recortar(texto, ancho, fuente, tam)
        self.c.setFont(fuente, tam)
        if alineacion == 'c':
            self.c.drawCentredString(x + ancho / 2, self.y, texto)
        elif alineacion == 'r':
            self.c.drawRightString(x + ancho - 4, self.y, texto)
        else:
            self.c.drawString(x + 4, self.y, texto)

    def dibujarEncabezadoTabla(self):
        self.c.setFillColor(GRIS)
        self.c.rect(self.margen, self.y - 5, self.ancho - 2 * self.margen, 18, stroke=0, fill=1)
        self.c.setFillColor(colors.black)
        x = self.margen
        for titulo, ancho, alineacion in self.columnas:
            self.escribirCelda(titulo, x, ancho, alineacion, 'Helvetica-Bold', 9)
            x += ancho
        self.y -= 22

    def fila(self, valores):
        if self.y < 70:
            self.nuevaPagina()
        self.c.setFillColor(colors.black)
        x = self.margen
        for valor, (titulo, ancho, alineacion) in zip(valores, self.columnas):
            self.escribirCelda(valor, x, ancho, alineacion, 'Helvetica', 9)
            x += ancho
        self.c.setStrokeColor(GRIS)
        self.c.setLineWidth(0.5)
        self.c.line(self.margen, self.y - 5, self.ancho - self.margen, self.y - 5)
        self.y -= 18

    def tabla(self, columnas, filas):
        self.columnas = columnas
        self.dibujarEncabezadoTabla()
        for f in filas:
            self.fila(f)

    def total(self, texto, valor):
        if self.y < 80:
            self.nuevaPagina()
        self.c.setStrokeColor(AZUL)
        self.c.setLineWidth(2)
        self.c.line(self.margen, self.y + 8, self.ancho - self.margen, self.y + 8)
        self.c.setFillColor(AZUL)
        self.c.setFont('Helvetica-Bold', 11)
        self.c.drawString(self.margen + 4, self.y - 8, texto)
        self.c.drawRightString(self.ancho - self.margen - 4, self.y - 8, valor)
        self.c.setFillColor(colors.black)

    def sinRegistros(self):
        self.c.setFont('Helvetica', 11)
        self.c.drawCentredString(self.ancho / 2, self.y - 20, 'No hay registros para mostrar.')

    def grabar(self):
        self.numerarPagina()
        self.c.save()


def nombreArchivo(base):
    # guarda en la carpeta "reportes"; la fecha y hora evitan sobrescribir un PDF abierto
    os.makedirs(CARPETA_REPORTES, exist_ok=True)
    sello = datetime.now().strftime('%Y%m%d_%H%M%S')
    return os.path.join(CARPETA_REPORTES, f'{base}_{sello}.pdf')


'''
REPORTE 1: VEHICULOS REGISTRADOS
'''
def generarReporteVehiculos(cbd):
    vehiculos = VehiculoDAO(cbd).listar()
    ruta = nombreArchivo('reporte_vehiculos')
    r = reporteTaller(ruta, 'VEHÍCULOS REGISTRADOS')
    if vehiculos:
        columnas = [('Nº', 40, 'c'), ('Código', 70, 'c'), ('Placa', 100, 'c'),
                    ('Marca', 120, 'l'), ('Modelo', 122, 'l'), ('Color', 80, 'l')]
        filas = [(i + 1, v.obtenerCodigo(), v.obtenerPlaca(), v.obtenerMarca(),
                  v.obtenerModelo(), v.obtenerColor()) for i, v in enumerate(vehiculos)]
        r.tabla(columnas, filas)
        r.total('TOTAL DE VEHÍCULOS', str(len(vehiculos)))
    else:
        r.sinRegistros()
    r.grabar()
    return ruta


'''
REPORTE 2: REPARACIONES POR PERIODO
Devuelve None si no hay reparaciones en el periodo
'''
def generarReportePeriodo(cbd, fechaInicial, fechaFinal):
    reparaciones = ReparacionDAO(cbd).listarPorFechas(fechaInicial, fechaFinal)
    if not reparaciones:
        return None
    placas = {v.obtenerCodigo(): v.obtenerPlaca() for v in VehiculoDAO(cbd).listar()}
    ruta = nombreArchivo('reporte_reparaciones_periodo')
    r = reporteTaller(ruta, 'REPARACIONES POR PERÍODO', f'Del {fechaInicial} al {fechaFinal}')
    columnas = [('Código', 50, 'c'), ('Fecha', 70, 'c'), ('Placa', 70, 'c'),
                ('Descripción', 200, 'l'), ('Estado', 72, 'c'), ('Costo', 70, 'r')]
    filas = [(x.obtenerIdReparacion(), x.obtenerFecha(),
              placas.get(x.obtenerCodigoVehiculo(), ''), x.obtenerDescripcion(),
              x.obtenerEstado(), f'{x.obtenerCostoTotal():.2f}') for x in reparaciones]
    r.tabla(columnas, filas)
    totalCosto = sum(x.obtenerCostoTotal() for x in reparaciones)
    r.total(f'COSTO TOTAL DEL PERÍODO ({len(reparaciones)} reparaciones)', f'{totalCosto:.2f}')
    r.grabar()
    return ruta


'''
REPORTE 3: COSTOS POR VEHICULO (historial acumulado)
'''
def generarReporteCostos(cbd):
    resumen = ReparacionDAO(cbd).resumenCostos()
    ruta = nombreArchivo('reporte_costos_vehiculos')
    r = reporteTaller(ruta, 'COSTO ACUMULADO POR VEHÍCULO')
    if resumen:
        columnas = [('Código', 50, 'c'), ('Placa', 80, 'c'), ('Marca', 110, 'l'),
                    ('Modelo', 112, 'l'), ('Reparaciones', 80, 'c'), ('Costo acumulado', 100, 'r')]
        filas = [(cod, placa, marca, modelo, cantidad, f'{total:.2f}')
                 for cod, placa, marca, modelo, cantidad, total in resumen]
        r.tabla(columnas, filas)
        r.total('TOTAL GENERAL DEL TALLER', f'{sum(f[5] for f in resumen):.2f}')
    else:
        r.sinRegistros()
    r.grabar()
    return ruta


'''
REPORTE 4: HISTORIAL DE REPARACIONES DE UN VEHICULO (con costo acumulado)
Devuelve None si el vehiculo no existe
'''
def generarReporteHistorial(cbd, codigoVehiculo):
    veh = VehiculoDAO(cbd).buscarPorCodigo(codigoVehiculo)
    if veh is None:
        return None
    rdao = ReparacionDAO(cbd)
    reparaciones = rdao.historial(codigoVehiculo)
    ruta = nombreArchivo('reporte_historial_' + veh.obtenerPlaca())
    subtitulo = (f'Vehículo {veh.obtenerCodigo()}: {veh.obtenerPlaca()} - '
                 f'{veh.obtenerMarca()} {veh.obtenerModelo()} ({veh.obtenerColor()})')
    r = reporteTaller(ruta, 'HISTORIAL DE REPARACIONES', subtitulo)
    if reparaciones:
        columnas = [('Código', 55, 'c'), ('Fecha', 75, 'c'), ('Descripción', 232, 'l'),
                    ('Estado', 80, 'c'), ('Costo', 90, 'r')]
        filas = [(x.obtenerIdReparacion(), x.obtenerFecha(), x.obtenerDescripcion(),
                  x.obtenerEstado(), f'{x.obtenerCostoTotal():.2f}') for x in reparaciones]
        r.tabla(columnas, filas)
        r.total(f'COSTO ACUMULADO ({len(reparaciones)} reparaciones)',
                f'{rdao.costoAcumulado(codigoVehiculo):.2f}')
    else:
        r.sinRegistros()
    r.grabar()
    return ruta
