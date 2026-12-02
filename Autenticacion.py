'''
AUTENTICACION DE USUARIOS
'''
from Proyecto_programacion import appConexionPostgres


class Autenticacion:

    @staticmethod
    def login(usuario, password):
        # Devuelve (username, rol, codigo_empleado) si los datos son correctos, o None si no
        cbd = appConexionPostgres()
        if not cbd.conectar():
            raise Exception('No se pudo conectar a la base de datos')

        try:
            sql = """
            SELECT username,
                   rol,
                   codigo_empleado
            FROM usuarios
            WHERE username=%s
            AND password=%s
            """
            cbd.cursor.execute(sql, (usuario, password))
            resultado = cbd.cursor.fetchone()
        finally:
            cbd.cerrarConexion()

        return resultado
