import os
import webbrowser
from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox
from Proyecto_programacion import (Vehiculo, Reparacion, appConexionPostgres,
                                   VehiculoDAO, ReparacionDAO, ESTADOS, fechaValida,
                                   RUTA_PROYECTO, tienePermiso, EmpleadoDAO, UsuarioDAO, ROLES)
from Autenticacion import Autenticacion
import reportes_taller

# Los iconos (PNG) estan en C:\ProyectoTalleMecanico\iconos y el logo en C:\ProyectoTalleMecanico
CARPETA_ICONOS = os.path.join(RUTA_PROYECTO, 'iconos')


NOMBRES_ROL = {'jefe': 'Jefe', 'recepcion': 'Recepción', 'mecanico': 'Mecánico'}


def cargarIcono(nombre, tam=20, carpeta=CARPETA_ICONOS):
    # carga un icono y lo reduce a ~20 px; si no existe devuelve None (el menu sigue funcionando)
    try:
        img = tk.PhotoImage(file=os.path.join(carpeta, nombre))
        factor = max(1, img.width() // tam)
        return img.subsample(factor, factor)
    except Exception:
        return None


def abrirPdf(ruta):
    try:
        os.startfile(ruta)            # Windows
    except AttributeError:
        webbrowser.open('file://' + ruta)


'''
VENTANA PRINCIPAL
'''
class ventanaPrincipal:
    def __init__(self, v, cbd, usuario):
        self.ventana = v
        self.cbd = cbd
        self.usuario = usuario   # (username, rol, codigo_empleado)
        self.rol = usuario[1]    # 'jefe', 'recepcion' o 'mecanico'
        self.ventana.geometry('700x420')
        self.ventana.title('Taller Mecánico')

        ttk.Label(self.ventana, text='SISTEMA DE GESTIÓN Y CONTROL',
                  font=('Helvetica', 18, 'bold')).pack(pady=(110, 0))
        ttk.Label(self.ventana, text='DE UN TALLER MECÁNICO',
                  font=('Helvetica', 18, 'bold')).pack()
        ttk.Label(self.ventana, text='Programación II - Gestión 2026',
                  font=('Helvetica', 11)).pack(pady=15)
        ttk.Label(self.ventana, text=f'Usuario: {usuario[0]}   |   Rol: {NOMBRES_ROL.get(usuario[1], usuario[1])}',
                  font=('Helvetica', 10)).pack(side='bottom', pady=10)

        self.iconos = {}   # guarda los iconos para que tkinter no los pierda
        self.crearMenu()

    def agregar(self, menu, texto, archivoIcono, comando, accion=None):
        opciones = {'label': texto, 'command': comando}
        if accion is not None and not tienePermiso(self.rol, accion):
            opciones['state'] = 'disabled'   # opcion en gris: el rol no tiene permiso
        icono = cargarIcono(archivoIcono)
        if icono is not None:
            self.iconos[archivoIcono] = icono
            opciones['image'] = icono
            opciones['compound'] = 'left'
        menu.add_command(**opciones)

    def crearMenu(self):
        barraMenu = tk.Menu(self.ventana)
        self.ventana.config(menu=barraMenu)

        menuVehiculos = tk.Menu(barraMenu, tearoff=0)
        menuReparaciones = tk.Menu(barraMenu, tearoff=0)
        menuCostos = tk.Menu(barraMenu, tearoff=0)
        menuReportes = tk.Menu(barraMenu, tearoff=0)
        menuUsuarios = tk.Menu(barraMenu, tearoff=0)
        menuAyuda = tk.Menu(barraMenu, tearoff=0)

        barraMenu.add_cascade(label='Vehículos', menu=menuVehiculos)
        barraMenu.add_cascade(label='Reparaciones', menu=menuReparaciones)
        barraMenu.add_cascade(label='Costos', menu=menuCostos)
        barraMenu.add_cascade(label='Reportes', menu=menuReportes)
        barraMenu.add_cascade(label='Usuarios', menu=menuUsuarios)
        barraMenu.add_cascade(label='Ayuda', menu=menuAyuda)

        self.agregar(menuVehiculos, 'Gestión de vehículos', 'vehiculo.png', self.abrirVehiculos)
        self.agregar(menuReparaciones, 'Gestión de reparaciones', 'reparacion.png', self.abrirReparaciones)
        self.agregar(menuCostos, 'Historial por vehículo', 'historial.png', self.abrirHistorial)
        self.agregar(menuCostos, 'Costo acumulado', 'costo.png', self.abrirCostos, 'costo_acumulado')
        self.agregar(menuReportes, 'Vehículos registrados', 'reporte_vehiculos.png', self.reporteVehiculos, 'reporte_vehiculos')
        self.agregar(menuReportes, 'Reparaciones por período', 'reporte_periodo.png', self.reportePeriodo, 'reporte_periodo')
        self.agregar(menuReportes, 'Costos por vehículo', 'reporte_costos.png', self.reporteCostos, 'reporte_costos')
        self.agregar(menuUsuarios, 'Gestión de usuarios', 'usuarios.png', self.abrirUsuarios, 'gestionar_usuarios')
        self.agregar(menuAyuda, 'Acerca de', 'acerca_de.png', self.acercaDe)
        self.agregar(menuAyuda, 'Salir', 'salir.png', self.salir)

    def abrirVehiculos(self):
        ventanaVehiculos(self.ventana, self.cbd, self.rol)

    def abrirReparaciones(self):
        ventanaReparaciones(self.ventana, self.cbd, self.rol)

    def abrirHistorial(self):
        ventanaHistorial(self.ventana, self.cbd)

    def abrirUsuarios(self):
        ventanaUsuarios(self.ventana, self.cbd, self.usuario[0])

    def abrirCostos(self):
        ventanaCostos(self.ventana, self.cbd)

    def abrirPdf(self, ruta):
        abrirPdf(ruta)

    def reporteVehiculos(self):
        try:
            self.abrirPdf(reportes_taller.generarReporteVehiculos(self.cbd))
        except Exception as e:
            messagebox.showerror('Reporte', f'No se pudo generar el reporte.\n{e}')

    def reporteCostos(self):
        try:
            self.abrirPdf(reportes_taller.generarReporteCostos(self.cbd))
        except Exception as e:
            messagebox.showerror('Reporte', f'No se pudo generar el reporte.\n{e}')

    def reportePeriodo(self):
        ventanaPeriodo(self.ventana, self)

    def generarReportePeriodo(self, fechaInicial, fechaFinal):
        # devuelve True si se genero el PDF (para cerrar la ventanita)
        if not fechaValida(fechaInicial) or not fechaValida(fechaFinal):
            messagebox.showwarning('Reporte', 'Fechas inválidas. Use el formato AAAA-MM-DD.')
            return False
        if fechaInicial > fechaFinal:
            messagebox.showwarning('Reporte', 'La fecha inicial no puede ser mayor a la final.')
            return False
        try:
            ruta = reportes_taller.generarReportePeriodo(self.cbd, fechaInicial, fechaFinal)
        except Exception as e:
            messagebox.showerror('Reporte', f'No se pudo generar el reporte.\n{e}')
            return False
        if ruta is None:
            messagebox.showinfo('Reporte', 'No hay reparaciones en ese período.')
            return False
        self.abrirPdf(ruta)
        return True

    def acercaDe(self):
        messagebox.showinfo('Acerca de',
                            'Sistema de Gestión y Control de un Taller Mecánico\n\n'
                            'Integrantes:\n'
                            'Coaquira Lucero Cristhian\n'
                            'Hidalgo Castro Gabriel Fernando\n'
                            'Condori Mamani Kevin Victor')

    def salir(self):
        self.cbd.cerrarConexion()
        self.ventana.destroy()


'''
VENTANA DE GESTION DE VEHICULOS
'''
class ventanaVehiculos(tk.Toplevel):
    def __init__(self, padre, cbd, rol):
        super().__init__(padre)
        self.title('Gestión de Vehículos')
        self.geometry('720x540')
        self.dao = VehiculoDAO(cbd)

        # ---- formulario ----
        marco = ttk.LabelFrame(self, text='Datos del vehículo')
        marco.pack(fill='x', padx=10, pady=8)
        self.campos = {}
        etiquetas = [('Código', 'codigo'), ('Marca', 'marca'), ('Modelo', 'modelo'),
                     ('Placa', 'placa'), ('Color', 'color')]
        for i, (texto, clave) in enumerate(etiquetas):
            fila, col = i // 2, (i % 2) * 2
            ttk.Label(marco, text=texto + ':').grid(row=fila, column=col, padx=8, pady=6, sticky='e')
            entrada = ttk.Entry(marco, width=25)
            entrada.grid(row=fila, column=col + 1, padx=8, pady=6, sticky='w')
            self.campos[clave] = entrada

        # ---- botones ----
        botones = ttk.Frame(self)
        botones.pack(pady=4)
        self.btnRegistrar = ttk.Button(botones, text='Registrar', command=self.registrar)
        self.btnRegistrar.grid(row=0, column=0, padx=5)
        self.btnModificar = ttk.Button(botones, text='Modificar', command=self.modificar)
        self.btnModificar.grid(row=0, column=1, padx=5)
        if not tienePermiso(rol, 'editar_vehiculo'):
            self.btnRegistrar.state(['disabled'])   # el mecanico solo consulta vehiculos
            self.btnModificar.state(['disabled'])
        self.btnEliminar = ttk.Button(botones, text='Eliminar', command=self.eliminar)
        self.btnEliminar.grid(row=0, column=2, padx=5)
        if not tienePermiso(rol, 'eliminar_vehiculo'):
            self.btnEliminar.state(['disabled'])   # solo el jefe puede eliminar
        ttk.Button(botones, text='Limpiar', command=self.limpiar).grid(row=0, column=3, padx=5)

        # ---- busqueda ----
        busqueda = ttk.LabelFrame(self, text='Buscar vehículo')
        busqueda.pack(fill='x', padx=10, pady=8)
        self.cmbBuscar = ttk.Combobox(busqueda, values=['Código', 'Placa'], state='readonly', width=10)
        self.cmbBuscar.current(0)
        self.cmbBuscar.grid(row=0, column=0, padx=8, pady=6)
        self.txtBuscar = ttk.Entry(busqueda, width=25)
        self.txtBuscar.grid(row=0, column=1, padx=8, pady=6)
        ttk.Button(busqueda, text='Buscar', command=self.buscar).grid(row=0, column=2, padx=5)
        ttk.Button(busqueda, text='Mostrar todos', command=self.mostrarTodos).grid(row=0, column=3, padx=5)

        # ---- tabla ----
        columnas = ('codigo', 'marca', 'modelo', 'placa', 'color')
        self.tabla = ttk.Treeview(self, columns=columnas, show='headings', height=10)
        for c in columnas:
            self.tabla.heading(c, text=c.capitalize().replace('Codigo', 'Código'))
            self.tabla.column(c, width=120, anchor='center')
        self.tabla.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        self.tabla.bind('<<TreeviewSelect>>', self.seleccionar)

        self.mostrarTodos()

    # ---- utilidades ----
    def leerFormulario(self):
        # devuelve un objeto Vehiculo con lo escrito, o None si el codigo no es numero
        v = Vehiculo()
        try:
            v.ponerCodigo(self.campos['codigo'].get().strip())
        except ValueError:
            messagebox.showwarning('Datos incorrectos', 'El código debe ser un número entero.', parent=self)
            return None
        v.ponerMarca(self.campos['marca'].get().strip())
        v.ponerModelo(self.campos['modelo'].get().strip())
        v.ponerPlaca(self.campos['placa'].get().strip())
        v.ponerColor(self.campos['color'].get().strip())
        return v

    def limpiar(self):
        for entrada in self.campos.values():
            entrada.delete(0, tk.END)
        self.txtBuscar.delete(0, tk.END)

    def cargarTabla(self, lista):
        self.tabla.delete(*self.tabla.get_children())
        for v in lista:
            self.tabla.insert('', tk.END, values=(v.obtenerCodigo(), v.obtenerMarca(),
                                                  v.obtenerModelo(), v.obtenerPlaca(),
                                                  v.obtenerColor()))

    def mostrarTodos(self):
        self.cargarTabla(self.dao.listar())

    def seleccionar(self, evento):
        # al hacer clic en una fila, sus datos pasan al formulario
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0])['values']
        for clave, valor in zip(self.campos.keys(), valores):
            self.campos[clave].delete(0, tk.END)
            self.campos[clave].insert(0, valor)

    def informar(self, ok, mensaje):
        if ok:
            messagebox.showinfo('Taller Mecánico', mensaje, parent=self)
        else:
            messagebox.showwarning('Taller Mecánico', mensaje, parent=self)

    # ---- acciones ----
    def registrar(self):
        v = self.leerFormulario()
        if v is None:
            return
        ok, mensaje = self.dao.alta(v)
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodos()

    def modificar(self):
        v = self.leerFormulario()
        if v is None:
            return
        ok, mensaje = self.dao.modificar(v)
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodos()

    def eliminar(self):
        v = self.leerFormulario()
        if v is None:
            return
        if not messagebox.askyesno('Confirmar',
                                   f'¿Eliminar el vehículo {v.obtenerCodigo()}?\n'
                                   'También se eliminarán todas sus reparaciones.',
                                   parent=self):
            return
        ok, mensaje = self.dao.baja(v.obtenerCodigo())
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodos()

    def buscar(self):
        texto = self.txtBuscar.get().strip()
        if texto == '':
            messagebox.showwarning('Buscar', 'Escriba un código o una placa.', parent=self)
            return
        if self.cmbBuscar.get() == 'Código':
            try:
                v = self.dao.buscarPorCodigo(int(texto))
            except ValueError:
                messagebox.showwarning('Buscar', 'El código debe ser un número entero.', parent=self)
                return
        else:
            v = self.dao.buscarPorPlaca(texto)
        if v is None:
            messagebox.showinfo('Buscar', 'No se encontró el vehículo.', parent=self)
            self.cargarTabla([])
        else:
            self.cargarTabla([v])


'''
FUNCIONES AUXILIARES PARA ELEGIR UN VEHICULO EN UN COMBOBOX
Cada vehiculo se muestra como: "1 - ABC123 - Toyota Corolla"
'''
def etiquetaVehiculo(v):
    return f'{v.obtenerCodigo()} - {v.obtenerPlaca()} - {v.obtenerMarca()} {v.obtenerModelo()}'


def codigoDeEtiqueta(texto):
    return int(texto.split(' - ')[0])


'''
VENTANA DE GESTION DE REPARACIONES
'''
class ventanaReparaciones(tk.Toplevel):
    def __init__(self, padre, cbd, rol):
        super().__init__(padre)
        self.title('Gestión de Reparaciones')
        self.geometry('860x600')
        self.rdao = ReparacionDAO(cbd)
        self.vdao = VehiculoDAO(cbd)

        # ---- formulario ----
        marco = ttk.LabelFrame(self, text='Datos de la reparación')
        marco.pack(fill='x', padx=10, pady=8)

        ttk.Label(marco, text='Código:').grid(row=0, column=0, padx=8, pady=6, sticky='e')
        self.txtId = ttk.Entry(marco, width=15)
        self.txtId.grid(row=0, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Vehículo:').grid(row=0, column=2, padx=8, pady=6, sticky='e')
        self.cmbVehiculo = ttk.Combobox(marco, state='readonly', width=38)
        self.cmbVehiculo.grid(row=0, column=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Fecha (AAAA-MM-DD):').grid(row=1, column=0, padx=8, pady=6, sticky='e')
        self.txtFecha = ttk.Entry(marco, width=15)
        self.txtFecha.grid(row=1, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Estado:').grid(row=1, column=2, padx=8, pady=6, sticky='e')
        self.cmbEstado = ttk.Combobox(marco, values=ESTADOS, state='readonly', width=18)
        self.cmbEstado.grid(row=1, column=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Descripción:').grid(row=2, column=0, padx=8, pady=6, sticky='e')
        self.txtDescripcion = ttk.Entry(marco, width=70)
        self.txtDescripcion.grid(row=2, column=1, columnspan=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Costo total:').grid(row=3, column=0, padx=8, pady=6, sticky='e')
        self.txtCosto = ttk.Entry(marco, width=15)
        self.txtCosto.grid(row=3, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Al modificar, el vehículo de la reparación no cambia.',
                  foreground='gray').grid(row=3, column=2, columnspan=2, padx=8, sticky='w')

        # ---- botones ----
        botones = ttk.Frame(self)
        botones.pack(pady=4)
        ttk.Button(botones, text='Registrar', command=self.registrar).grid(row=0, column=0, padx=5)
        ttk.Button(botones, text='Modificar', command=self.modificar).grid(row=0, column=1, padx=5)
        self.btnEliminar = ttk.Button(botones, text='Eliminar', command=self.eliminar)
        self.btnEliminar.grid(row=0, column=2, padx=5)
        if not tienePermiso(rol, 'eliminar_reparacion'):
            self.btnEliminar.state(['disabled'])   # solo el jefe puede eliminar
        ttk.Button(botones, text='Limpiar', command=self.limpiar).grid(row=0, column=3, padx=5)

        # ---- busqueda ----
        busqueda = ttk.LabelFrame(self, text='Buscar reparación por código')
        busqueda.pack(fill='x', padx=10, pady=8)
        self.txtBuscar = ttk.Entry(busqueda, width=20)
        self.txtBuscar.grid(row=0, column=0, padx=8, pady=6)
        ttk.Button(busqueda, text='Buscar', command=self.buscar).grid(row=0, column=1, padx=5)
        ttk.Button(busqueda, text='Mostrar todas', command=self.mostrarTodas).grid(row=0, column=2, padx=5)

        # ---- tabla ----
        columnas = ('codigo', 'fecha', 'descripcion', 'costo', 'estado', 'vehiculo')
        titulos = ('Código', 'Fecha', 'Descripción', 'Costo', 'Estado', 'Vehículo')
        anchos = (60, 90, 260, 80, 90, 150)
        self.tabla = ttk.Treeview(self, columns=columnas, show='headings', height=10)
        for c, t, a in zip(columnas, titulos, anchos):
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=a, anchor='center')
        self.tabla.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        self.tabla.bind('<<TreeviewSelect>>', self.seleccionar)

        self.cargarVehiculos()
        self.limpiar()
        self.mostrarTodas()

    # ---- utilidades ----
    def cargarVehiculos(self):
        vehiculos = self.vdao.listar()
        self.etiquetas = [etiquetaVehiculo(v) for v in vehiculos]
        self.placas = {v.obtenerCodigo(): v.obtenerPlaca() for v in vehiculos}
        self.cmbVehiculo['values'] = self.etiquetas

    def leerFormulario(self):
        r = Reparacion()
        try:
            r.ponerIdReparacion(self.txtId.get().strip())
        except ValueError:
            messagebox.showwarning('Datos incorrectos', 'El código debe ser un número entero.', parent=self)
            return None
        if self.cmbVehiculo.get() == '':
            messagebox.showwarning('Datos incorrectos', 'Seleccione un vehículo.', parent=self)
            return None
        r.ponerCodigoVehiculo(codigoDeEtiqueta(self.cmbVehiculo.get()))
        r.ponerFecha(self.txtFecha.get().strip())
        r.ponerDescripcion(self.txtDescripcion.get().strip())
        try:
            r.ponerCostoTotal(self.txtCosto.get().strip().replace(',', '.'))
        except ValueError:
            messagebox.showwarning('Datos incorrectos', 'El costo debe ser un número.', parent=self)
            return None
        r.ponerEstado(self.cmbEstado.get())
        return r

    def limpiar(self):
        self.txtId.delete(0, tk.END)
        self.cmbVehiculo.set('')
        self.txtFecha.delete(0, tk.END)
        self.txtFecha.insert(0, date.today().isoformat())   # fecha de hoy por defecto
        self.cmbEstado.set('')
        self.txtDescripcion.delete(0, tk.END)
        self.txtCosto.delete(0, tk.END)
        self.txtBuscar.delete(0, tk.END)

    def cargarTabla(self, lista):
        self.tabla.delete(*self.tabla.get_children())
        for r in lista:
            cod = r.obtenerCodigoVehiculo()
            vehiculo = f'{cod} - {self.placas.get(cod, "")}'
            self.tabla.insert('', tk.END, values=(r.obtenerIdReparacion(), r.obtenerFecha(),
                                                  r.obtenerDescripcion(),
                                                  f'{r.obtenerCostoTotal():.2f}',
                                                  r.obtenerEstado(), vehiculo))

    def mostrarTodas(self):
        self.cargarTabla(self.rdao.listar())

    def seleccionar(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0])['values']
        self.txtId.delete(0, tk.END)
        self.txtId.insert(0, valores[0])
        self.txtFecha.delete(0, tk.END)
        self.txtFecha.insert(0, valores[1])
        self.txtDescripcion.delete(0, tk.END)
        self.txtDescripcion.insert(0, valores[2])
        self.txtCosto.delete(0, tk.END)
        self.txtCosto.insert(0, valores[3])
        self.cmbEstado.set(valores[4])
        codVehiculo = int(str(valores[5]).split(' - ')[0])
        for etiqueta in self.etiquetas:
            if codigoDeEtiqueta(etiqueta) == codVehiculo:
                self.cmbVehiculo.set(etiqueta)

    def informar(self, ok, mensaje):
        if ok:
            messagebox.showinfo('Taller Mecánico', mensaje, parent=self)
        else:
            messagebox.showwarning('Taller Mecánico', mensaje, parent=self)

    # ---- acciones ----
    def registrar(self):
        r = self.leerFormulario()
        if r is None:
            return
        ok, mensaje = self.rdao.alta(r)
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodas()

    def modificar(self):
        r = self.leerFormulario()
        if r is None:
            return
        ok, mensaje = self.rdao.modificar(r)
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodas()

    def eliminar(self):
        try:
            codigo = int(self.txtId.get().strip())
        except ValueError:
            messagebox.showwarning('Datos incorrectos', 'Escriba o seleccione el código de la reparación.', parent=self)
            return
        if not messagebox.askyesno('Confirmar', f'¿Eliminar la reparación {codigo}?', parent=self):
            return
        ok, mensaje = self.rdao.baja(codigo)
        self.informar(ok, mensaje)
        if ok:
            self.limpiar()
            self.mostrarTodas()

    def buscar(self):
        texto = self.txtBuscar.get().strip()
        try:
            codigo = int(texto)
        except ValueError:
            messagebox.showwarning('Buscar', 'Escriba un código numérico.', parent=self)
            return
        r = self.rdao.buscar(codigo)
        if r is None:
            messagebox.showinfo('Buscar', 'No se encontró la reparación.', parent=self)
            self.cargarTabla([])
        else:
            self.cargarTabla([r])


'''
VENTANA DE HISTORIAL DE REPARACIONES DE UN VEHICULO
'''
class ventanaHistorial(tk.Toplevel):
    def __init__(self, padre, cbd):
        super().__init__(padre)
        self.title('Historial por Vehículo')
        self.geometry('760x460')
        self.cbd = cbd
        self.rdao = ReparacionDAO(cbd)
        self.vdao = VehiculoDAO(cbd)

        marco = ttk.Frame(self)
        marco.pack(fill='x', padx=10, pady=10)
        ttk.Label(marco, text='Vehículo:').pack(side='left', padx=5)
        self.etiquetas = [etiquetaVehiculo(v) for v in self.vdao.listar()]
        self.cmbVehiculo = ttk.Combobox(marco, values=self.etiquetas, state='readonly', width=45)
        self.cmbVehiculo.pack(side='left', padx=5)
        self.cmbVehiculo.bind('<<ComboboxSelected>>', lambda e: self.verHistorial())
        ttk.Button(marco, text='Ver historial', command=self.verHistorial).pack(side='left', padx=5)
        ttk.Button(marco, text='Generar PDF', command=self.generarPdf).pack(side='left', padx=5)

        columnas = ('codigo', 'fecha', 'descripcion', 'costo', 'estado')
        titulos = ('Código', 'Fecha', 'Descripción', 'Costo', 'Estado')
        anchos = (60, 90, 330, 90, 100)
        self.tabla = ttk.Treeview(self, columns=columnas, show='headings', height=12)
        for c, t, a in zip(columnas, titulos, anchos):
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=a, anchor='center')
        self.tabla.pack(fill='both', expand=True, padx=10)

        self.lblTotal = ttk.Label(self, text='Costo acumulado: 0.00', font=('Helvetica', 12, 'bold'))
        self.lblTotal.pack(pady=10)

    def generarPdf(self):
        if self.cmbVehiculo.get() == '':
            messagebox.showwarning('Historial', 'Seleccione un vehículo.', parent=self)
            return
        try:
            ruta = reportes_taller.generarReporteHistorial(self.cbd, codigoDeEtiqueta(self.cmbVehiculo.get()))
        except Exception as e:
            messagebox.showerror('Reporte', f'No se pudo generar el reporte.\n{e}', parent=self)
            return
        if ruta is None:
            messagebox.showwarning('Historial', 'El vehículo ya no existe.', parent=self)
        else:
            abrirPdf(ruta)

    def verHistorial(self):
        if self.cmbVehiculo.get() == '':
            messagebox.showwarning('Historial', 'Seleccione un vehículo.', parent=self)
            return
        codigo = codigoDeEtiqueta(self.cmbVehiculo.get())
        self.tabla.delete(*self.tabla.get_children())
        for r in self.rdao.historial(codigo):
            self.tabla.insert('', tk.END, values=(r.obtenerIdReparacion(), r.obtenerFecha(),
                                                  r.obtenerDescripcion(),
                                                  f'{r.obtenerCostoTotal():.2f}',
                                                  r.obtenerEstado()))
        self.lblTotal.config(text=f'Costo acumulado: {self.rdao.costoAcumulado(codigo):.2f}')


'''
VENTANA DE COSTO ACUMULADO DE TODOS LOS VEHICULOS
'''
class ventanaCostos(tk.Toplevel):
    def __init__(self, padre, cbd):
        super().__init__(padre)
        self.title('Costo Acumulado por Vehículo')
        self.geometry('760x440')
        self.rdao = ReparacionDAO(cbd)

        columnas = ('codigo', 'placa', 'marca', 'modelo', 'cantidad', 'total')
        titulos = ('Código', 'Placa', 'Marca', 'Modelo', 'Reparaciones', 'Costo acumulado')
        self.tabla = ttk.Treeview(self, columns=columnas, show='headings', height=12)
        for c, t in zip(columnas, titulos):
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=115, anchor='center')
        self.tabla.pack(fill='both', expand=True, padx=10, pady=10)

        self.lblTotal = ttk.Label(self, text='', font=('Helvetica', 12, 'bold'))
        self.lblTotal.pack()
        ttk.Button(self, text='Actualizar', command=self.cargar).pack(pady=10)
        self.cargar()

    def cargar(self):
        self.tabla.delete(*self.tabla.get_children())
        general = 0.0
        for cod, placa, marca, modelo, cantidad, total in self.rdao.resumenCostos():
            self.tabla.insert('', tk.END, values=(cod, placa, marca, modelo, cantidad, f'{total:.2f}'))
            general += total
        self.lblTotal.config(text=f'Total general del taller: {general:.2f}')


'''
VENTANA DE ADMINISTRACION DE USUARIOS Y EMPLEADOS (solo el jefe)
'''
class ventanaUsuarios(tk.Toplevel):
    NINGUNO = '(ninguno)'

    def __init__(self, padre, cbd, usernameActual):
        super().__init__(padre)
        self.title('Administración de Usuarios')
        self.geometry('760x580')
        self.udao = UsuarioDAO(cbd)
        self.edao = EmpleadoDAO(cbd)
        self.actual = usernameActual     # usuario que tiene la sesion abierta
        self.idSeleccionado = None

        libreta = ttk.Notebook(self)
        libreta.pack(fill='both', expand=True, padx=8, pady=8)
        self.pestUsuarios = ttk.Frame(libreta)
        self.pestEmpleados = ttk.Frame(libreta)
        libreta.add(self.pestUsuarios, text='Usuarios')
        libreta.add(self.pestEmpleados, text='Empleados')

        self.crearPestanaUsuarios()
        self.crearPestanaEmpleados()
        self.cargarComboEmpleados()
        self.mostrarUsuarios()
        self.mostrarEmpleados()

    def informar(self, ok, mensaje):
        if ok:
            messagebox.showinfo('Taller Mecánico', mensaje, parent=self)
        else:
            messagebox.showwarning('Taller Mecánico', mensaje, parent=self)

    # ================= PESTAÑA USUARIOS =================
    def crearPestanaUsuarios(self):
        marco = ttk.LabelFrame(self.pestUsuarios, text='Datos del usuario')
        marco.pack(fill='x', padx=8, pady=8)

        ttk.Label(marco, text='Usuario:').grid(row=0, column=0, padx=8, pady=6, sticky='e')
        self.txtUsuario = ttk.Entry(marco, width=22)
        self.txtUsuario.grid(row=0, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Contraseña:').grid(row=0, column=2, padx=8, pady=6, sticky='e')
        self.txtPassword = ttk.Entry(marco, width=22, show='*')
        self.txtPassword.grid(row=0, column=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Rol:').grid(row=1, column=0, padx=8, pady=6, sticky='e')
        self.cmbRol = ttk.Combobox(marco, values=ROLES, state='readonly', width=19)
        self.cmbRol.grid(row=1, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Empleado:').grid(row=1, column=2, padx=8, pady=6, sticky='e')
        self.cmbEmpleado = ttk.Combobox(marco, state='readonly', width=30)
        self.cmbEmpleado.grid(row=1, column=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Al modificar, deje la contraseña vacía para mantener la actual. '
                              'El jefe no necesita empleado.',
                  foreground='gray').grid(row=2, column=0, columnspan=4, padx=8, pady=(0, 6), sticky='w')

        botones = ttk.Frame(self.pestUsuarios)
        botones.pack(pady=4)
        ttk.Button(botones, text='Registrar', command=self.registrarUsuario).grid(row=0, column=0, padx=5)
        ttk.Button(botones, text='Modificar', command=self.modificarUsuario).grid(row=0, column=1, padx=5)
        ttk.Button(botones, text='Eliminar', command=self.eliminarUsuario).grid(row=0, column=2, padx=5)
        ttk.Button(botones, text='Limpiar', command=self.limpiarUsuario).grid(row=0, column=3, padx=5)

        columnas = ('id', 'usuario', 'rol', 'empleado')
        titulos = ('ID', 'Usuario', 'Rol', 'Empleado')
        anchos = (50, 160, 120, 300)
        self.tablaU = ttk.Treeview(self.pestUsuarios, columns=columnas, show='headings', height=10)
        for c, t, a in zip(columnas, titulos, anchos):
            self.tablaU.heading(c, text=t)
            self.tablaU.column(c, width=a, anchor='center')
        self.tablaU.pack(fill='both', expand=True, padx=8, pady=8)
        self.tablaU.bind('<<TreeviewSelect>>', self.seleccionarUsuario)

    def cargarComboEmpleados(self):
        self.etiquetasEmp = [self.NINGUNO] + [f'{c} - {n}' for c, n, cargo in self.edao.listar()]
        self.cmbEmpleado['values'] = self.etiquetasEmp

    def codigoEmpleadoElegido(self):
        texto = self.cmbEmpleado.get()
        if texto in ('', self.NINGUNO):
            return ''
        return texto.split(' - ')[0]

    def mostrarUsuarios(self):
        self.tablaU.delete(*self.tablaU.get_children())
        for idu, username, rol, codEmp, nombre in self.udao.listar():
            empleado = f'{codEmp} - {nombre}' if codEmp else '-'
            self.tablaU.insert('', tk.END, values=(idu, username, NOMBRES_ROL.get(rol, rol), empleado),
                               tags=(rol,))

    def limpiarUsuario(self):
        self.idSeleccionado = None
        self.txtUsuario.delete(0, tk.END)
        self.txtPassword.delete(0, tk.END)
        self.cmbRol.set('')
        self.cmbEmpleado.set('')
        self.tablaU.selection_remove(self.tablaU.selection())

    def seleccionarUsuario(self, evento):
        seleccion = self.tablaU.selection()
        if not seleccion:
            return
        idu = int(self.tablaU.item(seleccion[0])['values'][0])
        fila = self.udao.buscarPorId(idu)
        if fila is None:
            return
        self.idSeleccionado = idu
        self.txtUsuario.delete(0, tk.END)
        self.txtUsuario.insert(0, fila[1])
        self.txtPassword.delete(0, tk.END)            # la contraseña no se muestra
        self.cmbRol.set(fila[3])
        self.cmbEmpleado.set('')
        for etiqueta in self.etiquetasEmp:
            if fila[4] and etiqueta.split(' - ')[0] == fila[4]:
                self.cmbEmpleado.set(etiqueta)
        if not fila[4]:
            self.cmbEmpleado.set(self.NINGUNO)

    def registrarUsuario(self):
        ok, mensaje = self.udao.alta(self.txtUsuario.get(), self.txtPassword.get(),
                                     self.cmbRol.get(), self.codigoEmpleadoElegido())
        self.informar(ok, mensaje)
        if ok:
            self.limpiarUsuario()
            self.mostrarUsuarios()

    def modificarUsuario(self):
        if self.idSeleccionado is None:
            messagebox.showwarning('Usuarios', 'Seleccione un usuario de la tabla.', parent=self)
            return
        ok, mensaje = self.udao.modificar(self.idSeleccionado, self.txtUsuario.get(),
                                          self.txtPassword.get(), self.cmbRol.get(),
                                          self.codigoEmpleadoElegido(), self.actual)
        self.informar(ok, mensaje)
        if ok:
            self.limpiarUsuario()
            self.mostrarUsuarios()

    def eliminarUsuario(self):
        if self.idSeleccionado is None:
            messagebox.showwarning('Usuarios', 'Seleccione un usuario de la tabla.', parent=self)
            return
        if not messagebox.askyesno('Confirmar', '¿Eliminar el usuario seleccionado?', parent=self):
            return
        ok, mensaje = self.udao.baja(self.idSeleccionado, self.actual)
        self.informar(ok, mensaje)
        if ok:
            self.limpiarUsuario()
            self.mostrarUsuarios()

    # ================= PESTAÑA EMPLEADOS =================
    def crearPestanaEmpleados(self):
        marco = ttk.LabelFrame(self.pestEmpleados, text='Datos del empleado')
        marco.pack(fill='x', padx=8, pady=8)

        ttk.Label(marco, text='Código:').grid(row=0, column=0, padx=8, pady=6, sticky='e')
        self.txtCodEmp = ttk.Entry(marco, width=15)
        self.txtCodEmp.grid(row=0, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Nombre:').grid(row=0, column=2, padx=8, pady=6, sticky='e')
        self.txtNomEmp = ttk.Entry(marco, width=32)
        self.txtNomEmp.grid(row=0, column=3, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Cargo:').grid(row=1, column=0, padx=8, pady=6, sticky='e')
        self.cmbCargo = ttk.Combobox(marco, values=['Mecanico', 'Recepcionista', 'Administrativo'], width=17)
        self.cmbCargo.grid(row=1, column=1, padx=8, pady=6, sticky='w')

        ttk.Label(marco, text='Ejemplo de código: EMP004 (no se puede cambiar al modificar).',
                  foreground='gray').grid(row=1, column=2, columnspan=2, padx=8, sticky='w')

        botones = ttk.Frame(self.pestEmpleados)
        botones.pack(pady=4)
        ttk.Button(botones, text='Registrar', command=self.registrarEmpleado).grid(row=0, column=0, padx=5)
        ttk.Button(botones, text='Modificar', command=self.modificarEmpleado).grid(row=0, column=1, padx=5)
        ttk.Button(botones, text='Eliminar', command=self.eliminarEmpleado).grid(row=0, column=2, padx=5)
        ttk.Button(botones, text='Limpiar', command=self.limpiarEmpleado).grid(row=0, column=3, padx=5)

        columnas = ('codigo', 'nombre', 'cargo')
        titulos = ('Código', 'Nombre', 'Cargo')
        anchos = (100, 300, 150)
        self.tablaE = ttk.Treeview(self.pestEmpleados, columns=columnas, show='headings', height=10)
        for c, t, a in zip(columnas, titulos, anchos):
            self.tablaE.heading(c, text=t)
            self.tablaE.column(c, width=a, anchor='center')
        self.tablaE.pack(fill='both', expand=True, padx=8, pady=8)
        self.tablaE.bind('<<TreeviewSelect>>', self.seleccionarEmpleado)

    def mostrarEmpleados(self):
        self.tablaE.delete(*self.tablaE.get_children())
        for codigo, nombre, cargo in self.edao.listar():
            self.tablaE.insert('', tk.END, values=(codigo, nombre, cargo or ''))

    def limpiarEmpleado(self):
        self.txtCodEmp.delete(0, tk.END)
        self.txtNomEmp.delete(0, tk.END)
        self.cmbCargo.set('')
        self.tablaE.selection_remove(self.tablaE.selection())

    def seleccionarEmpleado(self, evento):
        seleccion = self.tablaE.selection()
        if not seleccion:
            return
        valores = self.tablaE.item(seleccion[0])['values']
        self.txtCodEmp.delete(0, tk.END)
        self.txtCodEmp.insert(0, valores[0])
        self.txtNomEmp.delete(0, tk.END)
        self.txtNomEmp.insert(0, valores[1])
        self.cmbCargo.set(valores[2])

    def actualizarEmpleados(self):
        # refresca la tabla de empleados y la lista de la pestaña de usuarios
        self.limpiarEmpleado()
        self.mostrarEmpleados()
        self.cargarComboEmpleados()
        self.mostrarUsuarios()

    def registrarEmpleado(self):
        ok, mensaje = self.edao.alta(self.txtCodEmp.get(), self.txtNomEmp.get(), self.cmbCargo.get())
        self.informar(ok, mensaje)
        if ok:
            self.actualizarEmpleados()

    def modificarEmpleado(self):
        ok, mensaje = self.edao.modificar(self.txtCodEmp.get(), self.txtNomEmp.get(), self.cmbCargo.get())
        self.informar(ok, mensaje)
        if ok:
            self.actualizarEmpleados()

    def eliminarEmpleado(self):
        codigo = self.txtCodEmp.get().strip()
        if codigo == '':
            messagebox.showwarning('Empleados', 'Seleccione un empleado de la tabla.', parent=self)
            return
        if not messagebox.askyesno('Confirmar', f'¿Eliminar al empleado {codigo}?', parent=self):
            return
        ok, mensaje = self.edao.baja(codigo)
        self.informar(ok, mensaje)
        if ok:
            self.actualizarEmpleados()


'''
VENTANITA PARA ELEGIR EL PERIODO DEL REPORTE
'''
class ventanaPeriodo(tk.Toplevel):
    def __init__(self, padre, principal):
        super().__init__(padre)
        self.title('Reparaciones por período')
        self.geometry('340x170')
        self.resizable(False, False)
        self.principal = principal

        hoy = date.today()
        ttk.Label(self, text='Fecha inicial (AAAA-MM-DD):').grid(row=0, column=0, padx=10, pady=12, sticky='e')
        self.txtInicial = ttk.Entry(self, width=14)
        self.txtInicial.grid(row=0, column=1, padx=5)
        self.txtInicial.insert(0, hoy.replace(day=1).isoformat())   # primer dia del mes

        ttk.Label(self, text='Fecha final (AAAA-MM-DD):').grid(row=1, column=0, padx=10, pady=12, sticky='e')
        self.txtFinal = ttk.Entry(self, width=14)
        self.txtFinal.grid(row=1, column=1, padx=5)
        self.txtFinal.insert(0, hoy.isoformat())

        ttk.Button(self, text='Generar PDF', command=self.generar).grid(row=2, column=0, columnspan=2, pady=10)

    def generar(self):
        if self.principal.generarReportePeriodo(self.txtInicial.get().strip(), self.txtFinal.get().strip()):
            self.destroy()


'''
VENTANA DE INICIO DE SESION
'''
class ventanaLogin:
    def __init__(self, v, alIngresar):
        self.ventana = v
        self.alIngresar = alIngresar   # funcion que se ejecuta cuando el acceso es correcto
        self.ventana.geometry('360x420')
        self.ventana.title('Inicio de sesión')
        self.ventana.resizable(False, False)

        self.marco = ttk.Frame(self.ventana)
        self.marco.pack(expand=True)

        self.logo = cargarIcono('logo.png', 100, RUTA_PROYECTO)
        if self.logo is not None:
            ttk.Label(self.marco, image=self.logo).pack(pady=(0, 10))
        ttk.Label(self.marco, text='TALLER MECÁNICO', font=('Helvetica', 16, 'bold')).pack()
        ttk.Label(self.marco, text='Inicio de sesión').pack(pady=(0, 15))

        ttk.Label(self.marco, text='Usuario:').pack(anchor='w')
        self.txtUsuario = ttk.Entry(self.marco, width=30)
        self.txtUsuario.pack(pady=(0, 8))
        ttk.Label(self.marco, text='Contraseña:').pack(anchor='w')
        self.txtPassword = ttk.Entry(self.marco, width=30, show='*')
        self.txtPassword.pack()
        ttk.Button(self.marco, text='Ingresar', command=self.ingresar).pack(pady=15)

        self.txtUsuario.focus()
        self.ventana.bind('<Return>', lambda evento: self.ingresar())   # Enter = Ingresar

    def ingresar(self):
        usuario = self.txtUsuario.get().strip()
        password = self.txtPassword.get()
        if usuario == '' or password == '':
            messagebox.showwarning('Inicio de sesión', 'Ingrese usuario y contraseña.')
            return
        try:
            datos = Autenticacion.login(usuario, password)
        except Exception as e:
            messagebox.showerror('Inicio de sesión', f'No se pudo verificar el usuario.\n{e}')
            return
        if datos is None:
            messagebox.showerror('Acceso denegado', 'Usuario o contraseña incorrectos.')
            self.txtPassword.delete(0, tk.END)
            return
        self.ventana.unbind('<Return>')
        self.marco.destroy()
        self.alIngresar(datos)


# PROGRAMA PRINCIPAL
if __name__ == '__main__':
    vx = tk.Tk()
    cbd = appConexionPostgres()
    if not cbd.conectar():
        messagebox.showerror('Error', 'No se pudo conectar a la base de datos Taller_Mecanico.')
        vx.destroy()
    else:
        def abrirSistema(usuario):
            app = ventanaPrincipal(vx, cbd, usuario)
            vx.protocol('WM_DELETE_WINDOW', app.salir)

        def cerrarLogin():
            cbd.cerrarConexion()
            vx.destroy()

        ventanaLogin(vx, abrirSistema)
        vx.protocol('WM_DELETE_WINDOW', cerrarLogin)
        vx.mainloop()
