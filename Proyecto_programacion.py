from datetime import datetime
import psycopg2
import os
from dotenv import load_dotenv

# Carpeta del proyecto: aqui estan el logo, la carpeta "iconos" y se guardan los PDF
RUTA_PROYECTO = r'C:\ProyectoTalleMecanico'

# Estados permitidos (deben coincidir con el CHECK de la tabla reparacion)
ESTADOS = ['Pendiente', 'En proceso', 'Terminado']

# PERMISOS POR ROL (jefe, recepcion, mecanico)
# Todos los usuarios pueden: ver y buscar vehiculos, registrar y modificar
# reparaciones y ver el historial de un vehiculo. Lo demas depende del rol.
PERMISOS = {
    'jefe':      {'editar_vehiculo', 'eliminar_vehiculo', 'eliminar_reparacion',
                  'reporte_vehiculos', 'costo_acumulado', 'reporte_periodo', 'reporte_costos',
                  'gestionar_usuarios'},
    'recepcion': {'editar_vehiculo', 'reporte_vehiculos'},
    'mecanico':  set()
}


def tienePermiso(rol, accion):
    return accion in PERMISOS.get(rol, set())


'''
CLASE VEHICULO
'''
class Vehiculo:
    def __init__(self):
        self.codigo = 0
        self.marca = ""
        self.modelo = ""
        self.placa = ""
        self.color = ""

    def leerDatos(self):
        self.codigo = int(input('Ingrese codigo del vehiculo...'))
        self.marca = input('Ingrese marca del vehiculo...')
        self.modelo = input('Ingrese el modelo del vehiculo...')
        self.placa = input('Ingrese la placa del vehiculo...')
        self.color = input('Ingrese el color del vehiculo...')

    def mostrarDatos(self):
        print('CODIGO: ', self.codigo)
        print('MARCA: ', self.marca)
        print('MODELO: ', self.modelo)
        print('PLACA: ', self.placa)
        print('COLOR: ', self.color)

    def obtenerCodigo(self):
        return self.codigo

    def obtenerMarca(self):
        return self.marca

    def obtenerModelo(self):
        return self.modelo

    def obtenerPlaca(self):
        return self.placa

    def obtenerColor(self):
        return self.color

    def ponerCodigo(self, codigo):
        self.codigo = int(codigo)

    def ponerMarca(self, marca):
        self.marca = marca

    def ponerModelo(self, modelo):
        self.modelo = modelo

    def ponerPlaca(self, placa):
        self.placa = placa

    def ponerColor(self, color):
        self.color = color


'''
CLASE REPARACION
'''
class Reparacion:
    def __init__(self):
        self.idReparacion = 0
        self.fecha = ""              # formato AAAA-MM-DD
        self.descripcion = ""
        self.costoTotal = 0.0
        self.estado = ""
        self.codigoVehiculo = 0      # codigo del vehiculo al que pertenece

    def leerDatos(self, veh):
        self.idReparacion = int(input('Ingrese el codigo de la reparacion...'))
        self.fecha = self.pedirFecha()
        self.descripcion = input('Ingrese la descripcion de la reparacion...')
        self.costoTotal = float(input('Ingrese el costo total de la reparacion...'))
        self.estado = self.pedirEstado()
        self.codigoVehiculo = veh.obtenerCodigo()

    def pedirFecha(self):
        # repite hasta que la fecha tenga formato valido AAAA-MM-DD
        while True:
            fecha = input('Ingrese la fecha (AAAA-MM-DD)...')
            try:
                datetime.strptime(fecha, '%Y-%m-%d')
                return fecha
            except ValueError:
                print('Fecha invalida. Ejemplo: 2026-10-15')

    def pedirEstado(self):
        # repite hasta que el estado sea uno de los permitidos
        while True:
            print('Estados permitidos:', ', '.join(ESTADOS))
            estado = input('Ingrese el estado de la reparacion...')
            if estado in ESTADOS:
                return estado
            print('Estado invalido.')

    def mostrarDatos(self):
        print('CODIGO REPARACION: ', self.idReparacion)
        print('FECHA: ', self.fecha)
        print('DESCRIPCION: ', self.descripcion)
        print('COSTO TOTAL: ', self.costoTotal)
        print('ESTADO: ', self.estado)
        print('CODIGO VEHICULO: ', self.codigoVehiculo)

    def obtenerIdReparacion(self):
        return self.idReparacion

    def obtenerFecha(self):
        return self.fecha

    def obtenerDescripcion(self):
        return self.descripcion

    def obtenerCostoTotal(self):
        return self.costoTotal

    def obtenerEstado(self):
        return self.estado

    def obtenerCodigoVehiculo(self):
        return self.codigoVehiculo

    def ponerIdReparacion(self, idReparacion):
        self.idReparacion = int(idReparacion)

    def ponerFecha(self, fecha):
        self.fecha = str(fecha)

    def ponerDescripcion(self, descripcion):
        self.descripcion = descripcion

    def ponerCostoTotal(self, costoTotal):
        self.costoTotal = float(costoTotal)

    def ponerEstado(self, estado):
        self.estado = estado

    def ponerCodigoVehiculo(self, codigoVehiculo):
        self.codigoVehiculo = int(codigoVehiculo)


'''
CLASE PARA CONECTAR A LA BASE DE DATOS
'''
class appConexionPostgres:
    def __init__(self):
        
        load_dotenv()
        self.nombrebd = os.getenv("DB_NAME")
        self.usuario = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.host = os.getenv("DB_HOST")
        self.port = os.getenv("DB_PORT")
        self.conexion = None
        self.cursor = None
        
    def conectar(self):
        try:
            self.conexion = psycopg2.connect(
                dbname=self.nombrebd,
                user=self.usuario,
                password=self.password,
                host=self.host,
                port=self.port
            )
            self.cursor = self.conexion.cursor()
            print('Conexión con exito a la BD')
            return True
        except Exception as e:
            print('Error al conectar a la BD', e)
            return False

    def ejecutar(self, sql, parametros=None):
        # para INSERT, UPDATE y DELETE: ejecuta y guarda los cambios
        try:
            self.cursor.execute(sql, parametros)
            self.conexion.commit()
            return True
        except Exception as e:
            self.conexion.rollback()   # deshace si algo falla
            print('Error al ejecutar la consulta', e)
            return False

    def consultar(self, sql, parametros=None):
        # para SELECT: devuelve la lista de filas (vacia si hay error)
        try:
            self.cursor.execute(sql, parametros)
            return self.cursor.fetchall()
        except Exception as e:
            self.conexion.rollback()
            print('Error al consultar', e)
            return []

    def cerrarConexion(self):
        if self.cursor:
            self.cursor.close()
        if self.conexion:
            self.conexion.close()
            print('Conexión a la BD cerrada')


'''
FUNCION AUXILIAR: valida una fecha con formato AAAA-MM-DD
'''
def fechaValida(texto):
    try:
        datetime.strptime(texto, '%Y-%m-%d')
        return True
    except ValueError:
        return False


'''
CLASE VEHICULO DAO (acceso a la tabla vehiculo)
Los metodos que modifican datos devuelven (ok, mensaje)
'''
class VehiculoDAO:
    def __init__(self, cbd):
        self.cbd = cbd   # objeto appConexionPostgres ya conectado

    def aObjeto(self, fila):
        # convierte una fila de la BD en un objeto Vehiculo
        v = Vehiculo()
        v.ponerCodigo(fila[0])
        v.ponerMarca(fila[1])
        v.ponerModelo(fila[2])
        v.ponerPlaca(fila[3])
        v.ponerColor(fila[4])
        return v

    def validar(self, veh):
        if veh.obtenerCodigo() <= 0:
            return 'El codigo debe ser un numero mayor a 0'
        if (veh.obtenerMarca().strip() == '' or veh.obtenerModelo().strip() == ''
                or veh.obtenerPlaca().strip() == '' or veh.obtenerColor().strip() == ''):
            return 'Todos los campos son obligatorios'
        return None

    def existeCodigo(self, codigo):
        return self.buscarPorCodigo(codigo) is not None

    def alta(self, veh):
        error = self.validar(veh)
        if error:
            return False, error
        if self.existeCodigo(veh.obtenerCodigo()):
            return False, 'Ya existe un vehiculo con ese codigo'
        if self.buscarPorPlaca(veh.obtenerPlaca()) is not None:
            return False, 'Ya existe un vehiculo con esa placa'
        ok = self.cbd.ejecutar(
            'INSERT INTO vehiculo (codigo, marca, modelo, placa, color) '
            'VALUES (%s, %s, %s, %s, %s)',
            (veh.obtenerCodigo(), veh.obtenerMarca(), veh.obtenerModelo(),
             veh.obtenerPlaca(), veh.obtenerColor()))
        if ok:
            return True, 'Vehiculo registrado'
        return False, 'No se pudo registrar el vehiculo'

    def listar(self):
        filas = self.cbd.consultar(
            'SELECT codigo, marca, modelo, placa, color FROM vehiculo ORDER BY codigo')
        return [self.aObjeto(f) for f in filas]

    def buscarPorCodigo(self, codigo):
        filas = self.cbd.consultar(
            'SELECT codigo, marca, modelo, placa, color FROM vehiculo WHERE codigo = %s',
            (codigo,))
        if filas:
            return self.aObjeto(filas[0])
        return None

    def buscarPorPlaca(self, placa):
        filas = self.cbd.consultar(
            'SELECT codigo, marca, modelo, placa, color FROM vehiculo '
            'WHERE UPPER(placa) = UPPER(%s)', (placa.strip(),))
        if filas:
            return self.aObjeto(filas[0])
        return None

    def modificar(self, veh):
        error = self.validar(veh)
        if error:
            return False, error
        if not self.existeCodigo(veh.obtenerCodigo()):
            return False, 'No existe un vehiculo con ese codigo'
        otro = self.buscarPorPlaca(veh.obtenerPlaca())
        if otro is not None and otro.obtenerCodigo() != veh.obtenerCodigo():
            return False, 'Esa placa ya pertenece a otro vehiculo'
        ok = self.cbd.ejecutar(
            'UPDATE vehiculo SET marca = %s, modelo = %s, placa = %s, color = %s '
            'WHERE codigo = %s',
            (veh.obtenerMarca(), veh.obtenerModelo(), veh.obtenerPlaca(),
             veh.obtenerColor(), veh.obtenerCodigo()))
        if ok:
            return True, 'Vehiculo modificado'
        return False, 'No se pudo modificar el vehiculo'

    def baja(self, codigo):
        # las reparaciones del vehiculo se eliminan solas (ON DELETE CASCADE)
        if not self.existeCodigo(codigo):
            return False, 'No existe un vehiculo con ese codigo'
        ok = self.cbd.ejecutar('DELETE FROM vehiculo WHERE codigo = %s', (codigo,))
        if ok:
            return True, 'Vehiculo eliminado junto con sus reparaciones'
        return False, 'No se pudo eliminar el vehiculo'


'''
CLASE REPARACION DAO (acceso a la tabla reparacion)
'''
class ReparacionDAO:
    COLUMNAS = 'id_reparacion, fecha, descripcion, costo_total, estado, codigo_vehiculo'

    def __init__(self, cbd):
        self.cbd = cbd

    def aObjeto(self, fila):
        r = Reparacion()
        r.ponerIdReparacion(fila[0])
        r.ponerFecha(fila[1])
        r.ponerDescripcion(fila[2])
        r.ponerCostoTotal(fila[3])
        r.ponerEstado(fila[4])
        r.ponerCodigoVehiculo(fila[5])
        return r

    def validar(self, rep):
        if rep.obtenerIdReparacion() <= 0:
            return 'El codigo de reparacion debe ser un numero mayor a 0'
        if not fechaValida(rep.obtenerFecha()):
            return 'Fecha invalida (use AAAA-MM-DD)'
        if rep.obtenerDescripcion().strip() == '':
            return 'La descripcion es obligatoria'
        if rep.obtenerCostoTotal() < 0:
            return 'El costo no puede ser negativo'
        if rep.obtenerEstado() not in ESTADOS:
            return 'Estado invalido (' + ', '.join(ESTADOS) + ')'
        return None

    def alta(self, rep):
        error = self.validar(rep)
        if error:
            return False, error
        if self.buscar(rep.obtenerIdReparacion()) is not None:
            return False, 'Ya existe una reparacion con ese codigo'
        # el vehiculo debe existir
        vdao = VehiculoDAO(self.cbd)
        if not vdao.existeCodigo(rep.obtenerCodigoVehiculo()):
            return False, 'El vehiculo indicado no existe'
        ok = self.cbd.ejecutar(
            'INSERT INTO reparacion (' + self.COLUMNAS + ') '
            'VALUES (%s, %s, %s, %s, %s, %s)',
            (rep.obtenerIdReparacion(), rep.obtenerFecha(), rep.obtenerDescripcion(),
             rep.obtenerCostoTotal(), rep.obtenerEstado(), rep.obtenerCodigoVehiculo()))
        if ok:
            return True, 'Reparacion registrada'
        return False, 'No se pudo registrar la reparacion'

    def listar(self):
        filas = self.cbd.consultar(
            'SELECT ' + self.COLUMNAS + ' FROM reparacion ORDER BY fecha, id_reparacion')
        return [self.aObjeto(f) for f in filas]

    def buscar(self, idReparacion):
        filas = self.cbd.consultar(
            'SELECT ' + self.COLUMNAS + ' FROM reparacion WHERE id_reparacion = %s',
            (idReparacion,))
        if filas:
            return self.aObjeto(filas[0])
        return None

    def modificar(self, rep):
        # modifica fecha, descripcion, costo y estado (el vehiculo no cambia)
        error = self.validar(rep)
        if error:
            return False, error
        if self.buscar(rep.obtenerIdReparacion()) is None:
            return False, 'No existe una reparacion con ese codigo'
        ok = self.cbd.ejecutar(
            'UPDATE reparacion SET fecha = %s, descripcion = %s, '
            'costo_total = %s, estado = %s WHERE id_reparacion = %s',
            (rep.obtenerFecha(), rep.obtenerDescripcion(), rep.obtenerCostoTotal(),
             rep.obtenerEstado(), rep.obtenerIdReparacion()))
        if ok:
            return True, 'Reparacion modificada'
        return False, 'No se pudo modificar la reparacion'

    def baja(self, idReparacion):
        if self.buscar(idReparacion) is None:
            return False, 'No existe una reparacion con ese codigo'
        ok = self.cbd.ejecutar(
            'DELETE FROM reparacion WHERE id_reparacion = %s', (idReparacion,))
        if ok:
            return True, 'Reparacion eliminada'
        return False, 'No se pudo eliminar la reparacion'

    def historial(self, codigoVehiculo):
        # reparaciones de un vehiculo, de la mas antigua a la mas reciente
        filas = self.cbd.consultar(
            'SELECT ' + self.COLUMNAS + ' FROM reparacion '
            'WHERE codigo_vehiculo = %s ORDER BY fecha, id_reparacion',
            (codigoVehiculo,))
        return [self.aObjeto(f) for f in filas]

    def costoAcumulado(self, codigoVehiculo):
        filas = self.cbd.consultar(
            'SELECT COALESCE(SUM(costo_total), 0) FROM reparacion '
            'WHERE codigo_vehiculo = %s', (codigoVehiculo,))
        return float(filas[0][0])

    def listarPorFechas(self, fechaInicial, fechaFinal):
        # reparaciones realizadas en un periodo (ambas fechas incluidas)
        if not fechaValida(fechaInicial) or not fechaValida(fechaFinal):
            return []
        filas = self.cbd.consultar(
            'SELECT ' + self.COLUMNAS + ' FROM reparacion '
            'WHERE fecha BETWEEN %s AND %s ORDER BY fecha, id_reparacion',
            (fechaInicial, fechaFinal))
        return [self.aObjeto(f) for f in filas]

    def resumenCostos(self):
        # para reportes: (codigo, placa, marca, modelo, nro reparaciones, costo total)
        filas = self.cbd.consultar(
            'SELECT v.codigo, v.placa, v.marca, v.modelo, COUNT(r.id_reparacion), '
            'COALESCE(SUM(r.costo_total), 0) '
            'FROM vehiculo v LEFT JOIN reparacion r ON r.codigo_vehiculo = v.codigo '
            'GROUP BY v.codigo, v.placa, v.marca, v.modelo ORDER BY v.codigo')
        return [(f[0], f[1], f[2], f[3], int(f[4]), float(f[5])) for f in filas]


'''
CLASE EMPLEADO DAO (tabla empleados)
Los metodos que modifican datos devuelven (ok, mensaje)
'''
class EmpleadoDAO:
    def __init__(self, cbd):
        self.cbd = cbd

    def listar(self):
        # filas: (codigo_empleado, nombre, cargo)
        return self.cbd.consultar(
            'SELECT codigo_empleado, nombre, cargo FROM empleados ORDER BY codigo_empleado')

    def buscar(self, codigo):
        filas = self.cbd.consultar(
            'SELECT codigo_empleado, nombre, cargo FROM empleados WHERE codigo_empleado = %s',
            (codigo,))
        if filas:
            return filas[0]
        return None

    def validar(self, codigo, nombre):
        if codigo == '' or nombre == '':
            return 'El código y el nombre son obligatorios'
        if len(codigo) > 10:
            return 'El código no puede tener más de 10 caracteres'
        if len(nombre) > 100:
            return 'El nombre no puede tener más de 100 caracteres'
        return None

    def alta(self, codigo, nombre, cargo):
        codigo, nombre, cargo = codigo.strip().upper(), nombre.strip(), cargo.strip()
        error = self.validar(codigo, nombre)
        if error:
            return False, error
        if self.buscar(codigo) is not None:
            return False, 'Ya existe un empleado con ese código'
        ok = self.cbd.ejecutar(
            'INSERT INTO empleados (codigo_empleado, nombre, cargo) VALUES (%s, %s, %s)',
            (codigo, nombre, cargo or None))
        if ok:
            return True, 'Empleado registrado'
        return False, 'No se pudo registrar el empleado'

    def modificar(self, codigo, nombre, cargo):
        codigo, nombre, cargo = codigo.strip().upper(), nombre.strip(), cargo.strip()
        error = self.validar(codigo, nombre)
        if error:
            return False, error
        if self.buscar(codigo) is None:
            return False, 'No existe un empleado con ese código'
        ok = self.cbd.ejecutar(
            'UPDATE empleados SET nombre = %s, cargo = %s WHERE codigo_empleado = %s',
            (nombre, cargo or None, codigo))
        if ok:
            return True, 'Empleado modificado'
        return False, 'No se pudo modificar el empleado'

    def baja(self, codigo):
        codigo = codigo.strip().upper()
        if self.buscar(codigo) is None:
            return False, 'No existe un empleado con ese código'
        usuarios = self.cbd.consultar(
            'SELECT COUNT(*) FROM usuarios WHERE codigo_empleado = %s', (codigo,))
        if usuarios and usuarios[0][0] > 0:
            return False, 'El empleado tiene un usuario asociado. Elimine primero el usuario.'
        ok = self.cbd.ejecutar('DELETE FROM empleados WHERE codigo_empleado = %s', (codigo,))
        if ok:
            return True, 'Empleado eliminado'
        return False, 'No se pudo eliminar el empleado'


'''
CLASE USUARIO DAO (tabla usuarios)
'''
ROLES = list(PERMISOS.keys())   # jefe, recepcion, mecanico


class UsuarioDAO:
    def __init__(self, cbd):
        self.cbd = cbd

    def listar(self):
        # filas: (id, username, rol, codigo_empleado, nombre del empleado)
        return self.cbd.consultar(
            "SELECT u.id, u.username, u.rol, COALESCE(u.codigo_empleado, ''), "
            "COALESCE(e.nombre, '') FROM usuarios u "
            "LEFT JOIN empleados e ON e.codigo_empleado = u.codigo_empleado ORDER BY u.id")

    def buscarPorId(self, idUsuario):
        # (id, username, password, rol, codigo_empleado)
        filas = self.cbd.consultar(
            'SELECT id, username, password, rol, codigo_empleado FROM usuarios WHERE id = %s',
            (idUsuario,))
        if filas:
            return filas[0]
        return None

    def buscarPorUsername(self, username):
        filas = self.cbd.consultar(
            'SELECT id, username, password, rol, codigo_empleado FROM usuarios '
            'WHERE username = %s', (username,))
        if filas:
            return filas[0]
        return None

    def contarJefes(self):
        filas = self.cbd.consultar("SELECT COUNT(*) FROM usuarios WHERE rol = 'jefe'")
        return filas[0][0]

    def validar(self, username, password, rol, codigoEmpleado, passwordObligatoria):
        if username == '':
            return 'El nombre de usuario es obligatorio'
        if ' ' in username or len(username) > 30:
            return 'El usuario no puede tener espacios ni más de 30 caracteres'
        if password == '' and passwordObligatoria:
            return 'La contraseña es obligatoria'
        if password != '' and (len(password) < 4 or len(password) > 100):
            return 'La contraseña debe tener entre 4 y 100 caracteres'
        if rol not in ROLES:
            return 'Seleccione un rol válido'
        if rol != 'jefe' and codigoEmpleado is None:
            return 'Los roles recepción y mecánico requieren un empleado asociado'
        if codigoEmpleado is not None and EmpleadoDAO(self.cbd).buscar(codigoEmpleado) is None:
            return 'El empleado indicado no existe'
        return None

    def alta(self, username, password, rol, codigoEmpleado):
        username = username.strip()
        codigoEmpleado = codigoEmpleado.strip() or None
        error = self.validar(username, password, rol, codigoEmpleado, True)
        if error:
            return False, error
        if self.buscarPorUsername(username) is not None:
            return False, 'Ese nombre de usuario ya existe'
        ok = self.cbd.ejecutar(
            'INSERT INTO usuarios (username, password, rol, codigo_empleado) '
            'VALUES (%s, %s, %s, %s)', (username, password, rol, codigoEmpleado))
        if ok:
            return True, 'Usuario registrado'
        return False, 'No se pudo registrar el usuario'

    def modificar(self, idUsuario, username, password, rol, codigoEmpleado, usernameActual):
        # password vacia = se mantiene la contraseña actual
        username = username.strip()
        codigoEmpleado = codigoEmpleado.strip() or None
        actual = self.buscarPorId(idUsuario)
        if actual is None:
            return False, 'No existe el usuario seleccionado'
        if actual[1] == usernameActual and (username != actual[1] or rol != actual[3]):
            return False, 'No puede cambiar su propio nombre de usuario ni su propio rol'
        error = self.validar(username, password, rol, codigoEmpleado, False)
        if error:
            return False, error
        otro = self.buscarPorUsername(username)
        if otro is not None and otro[0] != idUsuario:
            return False, 'Ese nombre de usuario ya existe'
        if actual[3] == 'jefe' and rol != 'jefe' and self.contarJefes() <= 1:
            return False, 'Debe existir al menos un usuario con rol jefe'
        if password == '':
            ok = self.cbd.ejecutar(
                'UPDATE usuarios SET username = %s, rol = %s, codigo_empleado = %s WHERE id = %s',
                (username, rol, codigoEmpleado, idUsuario))
        else:
            ok = self.cbd.ejecutar(
                'UPDATE usuarios SET username = %s, password = %s, rol = %s, '
                'codigo_empleado = %s WHERE id = %s',
                (username, password, rol, codigoEmpleado, idUsuario))
        if ok:
            return True, 'Usuario modificado'
        return False, 'No se pudo modificar el usuario'

    def baja(self, idUsuario, usernameActual):
        actual = self.buscarPorId(idUsuario)
        if actual is None:
            return False, 'No existe el usuario seleccionado'
        if actual[1] == usernameActual:
            return False, 'No puede eliminar su propio usuario'
        if actual[3] == 'jefe' and self.contarJefes() <= 1:
            return False, 'No se puede eliminar al único jefe'
        ok = self.cbd.ejecutar('DELETE FROM usuarios WHERE id = %s', (idUsuario,))
        if ok:
            return True, 'Usuario eliminado'
        return False, 'No se pudo eliminar el usuario'


# PROGRAMA PRINCIPAL (prueba de los DAO por consola)
if __name__ == "__main__":
    cbd = appConexionPostgres()
    if cbd.conectar():
        vdao = VehiculoDAO(cbd)
        rdao = ReparacionDAO(cbd)

        print('\n--- VEHICULOS ---')
        for v in vdao.listar():
            print(v.obtenerCodigo(), v.obtenerPlaca(), v.obtenerMarca(),
                  v.obtenerModelo(), v.obtenerColor())

        print('\n--- HISTORIAL DEL VEHICULO 1 ---')
        for r in rdao.historial(1):
            print(r.obtenerIdReparacion(), r.obtenerFecha(), r.obtenerDescripcion(),
                  r.obtenerCostoTotal(), r.obtenerEstado())
        print('Costo acumulado:', rdao.costoAcumulado(1))

        print('\n--- REPARACIONES ENTRE 2026-09-01 Y 2026-09-30 ---')
        for r in rdao.listarPorFechas('2026-09-01', '2026-09-30'):
            print(r.obtenerIdReparacion(), r.obtenerFecha(), r.obtenerDescripcion())

        # PRUEBA DE ALTA, MODIFICAR Y BAJA con un vehiculo temporal (codigo 999)
        print('\n--- PRUEBA CRUD (vehiculo temporal 999) ---')
        t = Vehiculo()
        t.ponerCodigo(999)
        t.ponerMarca('Prueba')
        t.ponerModelo('Modelo')
        t.ponerPlaca('TEST999')
        t.ponerColor('Gris')
        print(vdao.alta(t))
        print(vdao.alta(t))                      # repetido: debe rechazarlo
        t.ponerColor('Verde')
        print(vdao.modificar(t))
        rp = Reparacion()
        rp.ponerIdReparacion(999)
        rp.ponerFecha('2026-10-20')
        rp.ponerDescripcion('Reparacion de prueba')
        rp.ponerCostoTotal(100)
        rp.ponerEstado('Pendiente')
        rp.ponerCodigoVehiculo(999)
        print(rdao.alta(rp))
        print('Costo acumulado 999:', rdao.costoAcumulado(999))
        print(vdao.baja(999))                    # borra tambien la reparacion
        print('Reparacion 999 existe?', rdao.buscar(999) is not None)

        cbd.cerrarConexion()
