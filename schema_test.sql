-- 1. Tabla de Categorías
CREATE TABLE categorias (
    categoria_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT
);

-- 2. Tabla de Productos
CREATE TABLE productos (
    producto_id SERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    stock INTEGER DEFAULT 0,
    categoria_id INTEGER REFERENCES categorias(categoria_id)
);

-- 3. Tabla de Clientes
CREATE TABLE clientes (
    cliente_id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    fecha_registro DATE DEFAULT CURRENT_DATE
);

-- 4. Tabla de Órdenes
CREATE TABLE ordenes (
    orden_id SERIAL PRIMARY KEY,
    cliente_id INTEGER REFERENCES clientes(cliente_id),
    fecha_orden TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(50) CHECK (estado IN ('pendiente', 'pagado', 'enviado', 'cancelado'))
);

-- 5. Tabla de Detalle de Orden
CREATE TABLE detalle_orden (
    detalle_id SERIAL PRIMARY KEY,
    orden_id INTEGER REFERENCES ordenes(orden_id),
    producto_id INTEGER REFERENCES productos(producto_id),
    cantidad INTEGER NOT NULL,
    precio_unitario DECIMAL(10, 2) NOT NULL
);

-- 6. Tabla de Pagos
CREATE TABLE pagos (
    pago_id SERIAL PRIMARY KEY,
    orden_id INTEGER REFERENCES ordenes(orden_id),
    metodo_pago VARCHAR(50),
    monto_pagado DECIMAL(10, 2) NOT NULL,
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inserción de datos random para pruebas
INSERT INTO categorias (nombre, descripcion) VALUES
('Electrónica', 'Dispositivos y gadgets'),
('Libros', 'Literatura técnica y ficción'),
('Hogar', 'Artículos para el hogar');

INSERT INTO productos (nombre, precio, stock, categoria_id) VALUES
('Monitor Ultrawide 29', 4500.00, 15, 1),
('Teclado Mecánico RGB', 1200.00, 30, 1),
('Libro: Clean Code', 850.00, 10, 2),
('Silla Ergonómica', 3200.00, 5, 3);

INSERT INTO clientes (nombre, email) VALUES
('Juan Pérez', 'juan.perez@example.com'),
('Maria Garcia', 'm.garcia@test.io'),
('Carlos Ruiz', 'cruiz_dev@company.com');

INSERT INTO ordenes (cliente_id, estado) VALUES
(1, 'pagado'),
(2, 'pendiente'),
(3, 'enviado');

INSERT INTO detalle_orden (orden_id, producto_id, cantidad, precio_unitario) VALUES
(1, 1, 1, 4500.00),
(1, 2, 1, 1200.00),
(2, 3, 2, 850.00),
(3, 4, 1, 3200.00);

INSERT INTO pagos (orden_id, metodo_pago, monto_pagado) VALUES
(1, 'Tarjeta de Crédito', 5700.00),
(3, 'Transferencia SPEI', 3200.00);