import os 
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor

load_dotenv()

def obtener_conexion():
    """Lee las credenciales de .env y devuelve una conexión a Postgres"""

    conexion = psycopg2.connect(
        host=os.environ.get("DB_HOST"),
        port=os.environ.get("DB_PORT"),
        dbname=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD")
    )

    return conexion

def listar_gastos():
    """Devuelve una lista de diccionarios con los gastos y su categoría."""
    conexion = obtener_conexion()
    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT
                        gastos.id,
                        gastos.descripcion,
                        gastos.monto,
                        gastos.fecha,
                        categorias.nombre as categoria
                    FROM gastos
                    JOIN categorias
                        ON gastos.categoria_id = categorias.id
                    ORDER BY gastos.fecha DESC, gastos.id DESC
                    """
                )

                gastos = cursor.fetchall()

        return gastos
    finally:
        conexion.close()


def obtener_gasto(gasto_id):
    """Devuelve un gasto como diccionario o None si no existe"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT
                        gastos.id,
                        gastos.descripcion,
                        gastos.monto,
                        gastos.fecha,
                        gastos.categoria_id,
                        categorias.nombre as categoria
                    FROM gastos
                    JOIN categorias
                        ON gastos.categoria_id = categorias.id
                    WHERE gastos.id = %s
                    """,
                    (gasto_id,)
                )

                gasto = cursor.fetchone()

        return gasto

    finally:
        conexion.close()


def crear_gasto(descripcion, monto, fecha, categoria_id):
    """Registra un gasto nuevo y devuelve su id"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO gastos (
                        descripcion,
                        monto,
                        fecha,
                        categoria_id
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (descripcion, monto, fecha, categoria_id)
                )

                gasto_id = cursor.fetchone()[0]

        return gasto_id
    
    finally:
        conexion.close()


def listar_categorias():
    """Devuelve una lista de diccionarios con las categorías"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT id, nombre
                    FROM categorias
                    ORDER BY nombre
                    """
                )

                categorias = cursor.fetchall()

        return categorias

    finally:
        conexion.close()


def actualizar_gasto(
    gasto_id, descripcion, monto, fecha, categoria_id
):
    """Actualiza un gasto existente y devuelve si encontró la fila."""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE gastos
                    SET descripcion = %s,
                        monto = %s,
                        fecha = %s,
                        categoria_id = %s
                    WHERE id = %s
                    """,
                    (
                        descripcion,
                        monto,
                        fecha,
                        categoria_id,
                        gasto_id
                    )
                )
                actualizado = cursor.rowcount == 1

        return actualizado

    finally:
        conexion.close()


def eliminar_gasto(gasto_id):
    """Elimina un gasto y devuelve si encontró la fila"""
    conexion = obtener_conexion()
    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM gastos
                    WHERE id = %s
                    """,
                    (gasto_id,)
                )
                eliminado = cursor.rowcount == 1
        return eliminado

    finally:
        conexion.close()


def crear_categoria(nombre):
    """Crea una categoría y devuelve su ID"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO categorias (nombre)
                    VALUES (%s)
                    RETURNING id
                    """,
                    (nombre,)
                )
                categoria_id = cursor.fetchone()[0]

        return categoria_id

    finally:
        conexion.close()


def eliminar_categoria(categoria_id):
    """Elimina una categoría y devuelve si encontró la fila"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM categorias
                    WHERE id = %s
                    """,
                    (categoria_id,)
                )
                eliminada = cursor.rowcount == 1

        return eliminada
    finally:
        conexion.close()


def listar_categorias_con_cantidad_gastos():
    """Devuelve las categorías con su cantidad de gastos."""
    conexion = obtener_conexion()
    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT
                        c.id,
                        c.nombre,
                        COUNT(g.id) AS cantidad_gastos
                    FROM categorias AS c
                    LEFT JOIN gastos AS g
                        ON c.id = g.categoria_id
                    GROUP BY c.id, c.nombre
                    ORDER BY c.nombre
                    """
                )
                categorias = cursor.fetchall()

        return categorias
    finally:
        conexion.close()


def listar_gastos_por_rango(inicio, fin):
    """Devuelve los gastos desde inicio (incluido) hasta fin (excluido)"""
    conexion = obtener_conexion()
    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT
                        g.id,
                        g.descripcion,
                        g.monto,
                        g.fecha,
                        c.nombre AS categoria
                    FROM gastos AS g
                    JOIN categorias AS c
                        ON g.categoria_id = c.id
                    WHERE g.fecha >= %s
                        AND g.fecha < %s
                    ORDER BY g.fecha DESC, g.id DESC
                    """,
                    (inicio, fin)
                )
                gastos = cursor.fetchall()

        return gastos
    finally:
        conexion.close()


def listar_totales_por_categoria():
    """Devuelve el total de gastos agrupados por categoría"""
    conexion = obtener_conexion()

    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT
                        categorias.nombre AS categoria,
                        COALESCE(SUM(gastos.monto), 0) AS total
                    FROM categorias
                    LEFT JOIN gastos
                        ON categorias.id = gastos.categoria_id
                    GROUP BY categorias.nombre
                    ORDER BY total DESC, categoria ASC
                    """
                )
                totales = cursor.fetchall()

        return totales
    finally:
        conexion.close()


def obtener_promedio_gastos():
    """Devuelve el promedio de los gastos o None si no hay registros."""
    conexion = obtener_conexion()
    try:
        with conexion:
            with conexion.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:
                cursor.execute(
                    """
                    SELECT ROUND(AVG(monto), 2) AS promedio
                    FROM gastos
                    """
                )
                resultado = cursor.fetchone()

        return resultado["promedio"]
    finally:
        conexion.close()

if __name__ == "__main__":
    print("LISTAR GASTOS")
    print(listar_gastos())

    print("\nLISTAR CATEGORIAS")
    print(listar_categorias())

    print("\nOBTENER GASTO 0")
    print(obtener_gasto(0))

    print("\nOBTENER GASTO 1")
    print(obtener_gasto(1))

