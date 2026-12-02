-- Tabla VEHICULO
CREATE TABLE vehiculo (
    codigo  INTEGER      PRIMARY KEY,
    marca   VARCHAR(50)  NOT NULL,
    modelo  VARCHAR(50)  NOT NULL,
    placa   VARCHAR(20)  NOT NULL UNIQUE,
    color   VARCHAR(30)  NOT NULL
);
 
-- Tabla REPARACION
CREATE TABLE reparacion (
    id_reparacion    INTEGER        PRIMARY KEY,
    fecha            DATE           NOT NULL,
    descripcion      VARCHAR(200)   NOT NULL,
    costo_total      NUMERIC(10,2)  NOT NULL CHECK (costo_total >= 0),
    estado           VARCHAR(20)    NOT NULL
                     CHECK (estado IN ('Pendiente', 'En proceso', 'Terminado')),
    codigo_vehiculo  INTEGER        NOT NULL,
    FOREIGN KEY (codigo_vehiculo)
        REFERENCES vehiculo (codigo)
        ON DELETE CASCADE
);
 
-- Datos de prueba
INSERT INTO vehiculo (codigo, marca, modelo, placa, color) VALUES
(1, 'Toyota',    'Corolla', 'ABC123', 'Rojo'),
(2, 'Nissan',    'Sentra',  'XYZ456', 'Azul'),
(3, 'Chevrolet', 'Onix',    'DEF789', 'Negro');
 
INSERT INTO reparacion (id_reparacion, fecha, descripcion, costo_total, estado, codigo_vehiculo) VALUES
(1, '2026-09-10', 'Cambio de aceite y filtros', 350.00, 'Terminado',  1),
(2, '2026-09-18', 'Cambio de pastillas de freno', 520.50, 'Terminado', 1),
(3, '2026-10-02', 'Revision del motor',           800.00, 'En proceso', 2),
(4, '2026-10-15', 'Alineacion y balanceo',        200.00, 'Pendiente',  3);
 
-- Verificacion
SELECT * FROM vehiculo;
SELECT * FROM reparacion;
 
-- Prueba del costo acumulado por vehiculo (lo usaremos en Python)
SELECT v.codigo, v.placa, COALESCE(SUM(r.costo_total), 0) AS costo_acumulado
FROM vehiculo v
LEFT JOIN reparacion r ON r.codigo_vehiculo = v.codigo
GROUP BY v.codigo, v.placa
ORDER BY v.codigo;

--------------------------------------------------------
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS empleados;

--CREAR LA TABLA EMPLEADOS
CREATE TABLE empleados(
    codigo_empleado VARCHAR(10) PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    cargo VARCHAR(30)
);

--CREAR LA TABLA USUARIOS
CREATE TABLE usuarios(
    id SERIAL PRIMARY KEY,
    username VARCHAR(30) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    rol VARCHAR(20) NOT NULL,
    codigo_empleado VARCHAR(10),

    FOREIGN KEY(codigo_empleado)
    REFERENCES empleados(codigo_empleado)
);

--INSERTAR EMPLEADOS (cambiar los nombres por los reales si se desea)
INSERT INTO empleados
VALUES
('EMP001','Carlos Mamani','Mecanico'),
('EMP002','Luis Vargas','Mecanico'),
('EMP003','Ana Rodriguez','Recepcionista');

--INSERTAR USUARIOS (roles: jefe, recepcion, mecanico)
INSERT INTO usuarios
(username,password,rol,codigo_empleado)
VALUES
('emp001','12345','mecanico','EMP001'),
('emp002','12345','mecanico','EMP002'),
('emp003','12345','recepcion','EMP003');

--INSERTAR EL USUARIO DEL JEFE DEL TALLER (sin empleado asociado)
INSERT INTO usuarios
(username,password,rol,codigo_empleado)
VALUES
('jefe01','admin','jefe',NULL);

SELECT * FROM empleados;
SELECT * FROM usuarios;
