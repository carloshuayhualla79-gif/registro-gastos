
DROP TABLE IF EXISTS gastos;
DROP TABLE IF EXISTS categorias;

CREATE TABLE categorias(
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE CHECK (TRIM(nombre) <> '')
);

CREATE UNIQUE INDEX categorias_nombre_lower_unique
ON categorias (LOWER(nombre));

CREATE TABLE gastos(
    id SERIAL PRIMARY KEY,
    descripcion VARCHAR(200),
    monto NUMERIC(10, 2) NOT NULL CHECK (monto > 0),
    fecha DATE NOT NULL,
    categoria_id INT NOT NULL REFERENCES categorias(id)
);

INSERT INTO categorias(nombre)
VALUES
('Comida'),
('Transporte'),
('Estudios'),
('Ropa'),
('Entretenimiento');

INSERT INTO gastos(descripcion, monto, fecha, categoria_id)
VALUES
('Almuerzo', 15.00, '2026-01-05', 1),
('Pasaje de bus', 2.50, '2026-01-06', 2),
('Cuaderno', 8.00, '2026-01-10', 3),
('Polo', 35.00, '2026-01-15', 4),

('Compra de menú', 12.00, '2026-02-03', 1),
('Pasajes de la semana', 15.00, '2026-02-07', 2),
('Impresiones', 5.00, '2026-02-11', 3),
('Pantalón', 60.00, '2026-02-16', 4),

('Compra de mercado', 40.00, '2026-03-02', 1),
('Taxi', 18.00, '2026-03-08', 2),
('Libro de programación', 55.00, '2026-03-12', 3),
('Zapatillas', 120.00, '2026-03-18', 4),

('Desayuno', 10.00, '2026-04-02', 1),
('Pasaje de regreso', 3.00, '2026-04-08', 2),
('Sesión de programación', 25.00, '2026-04-15', 3);

INSERT INTO gastos(descripcion, monto, fecha, categoria_id)
VALUES
('Postre', 8.00, '2026-04-15', 1);