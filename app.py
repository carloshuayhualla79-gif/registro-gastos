
from flask import Flask, render_template, request, redirect, url_for, abort, jsonify
from db import (
    listar_gastos,
    obtener_gasto,
    listar_categorias,
    crear_gasto,
    actualizar_gasto,
    eliminar_gasto,
    crear_categoria,
    eliminar_categoria,
    listar_categorias_con_cantidad_gastos,
    listar_gastos_por_rango,
    listar_totales_por_categoria,
    obtener_promedio_gastos
)
import psycopg2
from psycopg2.errors import UniqueViolation, ForeignKeyViolation
from datetime import date
from decimal import Decimal, InvalidOperation
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ["http://localhost:5173"]
        }
    }
)


def es_ruta_api():
    """Indica si la petición pertenece a la API."""
    return request.path.startswith("/api/")


@app.errorhandler(404)
def manejar_error_404(error):
    """Devuelve los errores 404 de la API en JSON y conserva los HTML."""
    if es_ruta_api():
        return respuesta_error("La ruta de la API no existe.", 404)

    return error


@app.errorhandler(405)
def manejar_error_405(error):
    """Devuelve los errores 405 de la API en JSON y conserva los HTML."""
    if es_ruta_api():
        respuesta, codigo = respuesta_error(
            "Método no permitido.", 405
        )
        cabeceras = {"Allow": ", ".join(error.valid_methods)}
        return respuesta, codigo, cabeceras

    return error


@app.errorhandler(500)
def manejar_error_500(error):
    """Devuelve los errores 500 de la API en JSON y conserva los HTML."""
    if es_ruta_api():
        return respuesta_error("Error interno del servidor.", 500)

    return error


@app.errorhandler(psycopg2.OperationalError)
def error_conexion(error):
    """Devuelve un error JSON para la API y HTML para las rutas normales."""
    app.logger.error("Error de conexion a PostgreSql: %s", error)

    if es_ruta_api():
        return respuesta_error(
            "No se pudo conectar con la base de datos.", 503
        )

    return render_template("error_db.html"), 503


def respuesta_error(mensaje, codigo, campos=None):
    """Devuelve una respuesta de error en formato JSON."""
    if campos is None:
        campos = {}

    return jsonify({
        "error": {
            "mensaje": mensaje,
            "campos": campos
        }
    }), codigo


def obtener_datos_json():
    """Obtiene y valida el cuerpo JSON de una petición."""
    if not request.is_json:
        return None, respuesta_error(
            "El Content-Type debe ser application/json.",
            400
        )

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):
        return None, respuesta_error(
            "El cuerpo debe contener un objeto JSON.",
            400
        )

    return datos, None


def aplanar_errores(errores):
    """Convierte un diccionario de errores por campo en una lista plana."""
    return [
        mensaje
        for mensajes in errores.values()
        for mensaje in mensajes
    ]


def validar_datos_gasto(descripcion, monto_entrada, fecha, categoria):
    """Valida y prepara los datos de un gasto para guardarlo."""
    errores = {}

    if descripcion is None or isinstance(descripcion, str):
        descripcion = (descripcion or "").strip() or None
    else:
        descripcion = None
        errores.setdefault("descripcion", []).append(
            "La descripción debe ser texto"
        )

    if descripcion and len(descripcion) > 200:
        errores.setdefault("descripcion", []).append(
            "La descripción no puede superar los 200 caracteres"
        )

    monto = None

    if isinstance(monto_entrada, bool) or not isinstance(
        monto_entrada, (str, int)
    ):
        errores.setdefault("monto", []).append(
            "El monto debe ser un número válido"
        )
    else:
        try:
            monto = Decimal(monto_entrada)
        except InvalidOperation:
            errores.setdefault("monto", []).append(
                "El monto debe ser un número válido"
            )

    if monto is not None:
        if not monto.is_finite():
            errores.setdefault("monto", []).append(
                "El monto debe ser un número finito"
            )
        else:
            if monto <= 0:
                errores.setdefault("monto", []).append(
                    "El monto debe ser mayor a cero"
                )

            if monto > Decimal("99999999.99"):
                errores.setdefault("monto", []).append(
                    "El monto es demasiado grande"
                )

            if monto.normalize().as_tuple().exponent < -2:
                errores.setdefault("monto", []).append(
                    "El monto solo puede tener dos decimales"
                )

    if not fecha:
        errores.setdefault("fecha", []).append(
            "Debes ingresar una fecha"
        )
    elif not isinstance(fecha, str):
        errores.setdefault("fecha", []).append(
            "Debes ingresar una fecha válida"
        )
    else:
        try:
            date.fromisoformat(fecha)
        except ValueError:
            errores.setdefault("fecha", []).append(
                "Debes ingresar una fecha válida"
            )

    categoria_id = None

    if not categoria:
        errores.setdefault("categoria", []).append(
            "Debes seleccionar una categoría"
        )
    elif isinstance(categoria, bool):
        errores.setdefault("categoria", []).append(
            "Debes seleccionar una categoría válida"
        )
    elif isinstance(categoria, (str, int)):
        try:
            categoria_id = int(categoria)
        except ValueError:
            errores.setdefault("categoria", []).append(
                "Debes seleccionar una categoría válida"
            )
    else:
        errores.setdefault("categoria", []).append(
            "Debes seleccionar una categoría válida"
        )

    datos = {
        "descripcion": descripcion,
        "monto": monto,
        "fecha": fecha,
        "categoria_id": categoria_id
    }

    return datos, errores


def gasto_a_diccionario(gasto):
    """Convierte un gasto en un diccionario listo para JSON"""
    return {
        **gasto,
        "monto": float(gasto["monto"]),
        "fecha": gasto["fecha"].isoformat()
    }


def total_a_diccionario(total):
    """Convierte el total de una categoría en un diccionario listo para JSON"""
    return {
        **total,
        "total": float(total["total"])
    }


def validar_nombre_categoria(nombre):
    """Valida y prepara el nombre de una categoría."""
    errores = {}

    if nombre is None:
        errores.setdefault("nombre", []).append(
            "El nombre de la categoría es obligatorio"
        )
    elif not isinstance(nombre, str):
        errores.setdefault("nombre", []).append(
            "El nombre de la categoría debe ser texto"
        )
    else:
        nombre = nombre.strip()

        if not nombre:
            errores.setdefault("nombre", []).append(
                "El nombre de la categoría es obligatorio"
            )
        elif len(nombre) > 100:
            errores.setdefault("nombre", []).append(
                "El nombre no puede superar los 100 caracteres"
            )

    return nombre, errores


@app.route("/")
def pagina_principal():
    """Muestra la página principal"""
    return render_template("inicio.html", nombre="carlos")


def obtener_rango_fechas(mes):
    """Convierte un mes en formato AAAA-MM en un rango de fechas.
    Devuelve (inicio, fin) si es válido o (None, None) si es inválido."""
    try:
        anio, numero_mes = map(int, mes.split("-"))

        inicio = date(anio, numero_mes, 1)

        if numero_mes == 12:
            fin = date(anio + 1, 1, 1)
        else:
            fin = date(anio, numero_mes + 1, 1)

        return inicio, fin

    except (ValueError, TypeError):
        return None, None


def obtener_categorias_mayor_gasto(totales):
    """Devuelve las categorías con el mayor gasto, o una lista vacía si no hay gastos"""
    if not totales:
        return []

    mayor_total = max(categoria["total"] for categoria in totales)

    if mayor_total == 0:
        return []

    return [
        categoria for categoria in totales
        if categoria["total"] == mayor_total
    ]


@app.route("/gastos")
def mostrar_gastos():
    """Muestra los gastos y permite buscar por mes y año, avisa si el mes es inválido"""
    mes = request.args.get("mes", "")
    error = None

    if mes:
        inicio, fin = obtener_rango_fechas(mes)

        if inicio is None:
            error = "El mes seleccionado no es válido"

            return render_template(
                "gastos.html",
                gastos=[],
                mes=mes,
                error=error
            ), 400

        gastos = listar_gastos_por_rango(inicio, fin)
    else:
        gastos = listar_gastos()

    return render_template(
        "gastos.html",
        gastos=gastos,
        mes=mes,
        error=error
    )


@app.route("/categorias", methods=["GET", "POST"])
def mostrar_categorias():
    """Muestra las categorías y permite crear una nueva."""
    error = None
    nombre = ""

    if request.method == "POST":
        nombre = request.form.get("nombre", "")
        nombre_limpio, errores = validar_nombre_categoria(nombre)

        if errores:
            errores_lista = aplanar_errores(errores)
            error = ", ".join(errores_lista)
        else:
            try:
                crear_categoria(nombre_limpio)
            except UniqueViolation:
                error = (
                    "Ya existe una categoría con ese nombre."
                )
            else:
                return redirect(url_for("mostrar_categorias"))

    categorias = listar_categorias_con_cantidad_gastos()

    return render_template(
        "categorias.html",
        categorias=categorias,
        error=error,
        nombre=nombre
    )


@app.route("/gastos/nuevo", methods=["GET", "POST"])
def nuevo_gasto():
    """Agrega un nuevo gasto y muestra el formulario"""
    if request.method == "POST":
        descripcion = request.form.get("descripcion")
        monto_texto = request.form.get("monto")
        fecha = request.form.get("fecha")
        categoria = request.form.get("categoria")

        datos, errores = validar_datos_gasto(
            descripcion,
            monto_texto,
            fecha,
            categoria
        )

        if not errores:
            try:
                crear_gasto(**datos)
            except psycopg2.errors.ForeignKeyViolation:
                errores.setdefault("categoria", []).append(
                    "La categoría seleccionada no existe. "
                    "Selecciona otra categoría."
                )

        if errores:
            errores_lista = aplanar_errores(errores)

            return render_template(
                "formulario_gasto.html",
                errores=errores_lista,
                descripcion=descripcion,
                monto=monto_texto,
                fecha=fecha,
                categoria=categoria,
                categorias=listar_categorias(),
                modo_edicion=False
            )

        return redirect(url_for("mostrar_gastos"))

    return render_template(
        "formulario_gasto.html",
        categorias=listar_categorias(),
        modo_edicion=False
    )


@app.route("/gastos/<int:gasto_id>")
def detalle_gasto(gasto_id):
    """Muestra el detalle de un gasto"""
    gasto = obtener_gasto(gasto_id)

    if gasto is None:
        abort(404)

    return render_template("detalle_gasto.html", gasto=gasto)


@app.route(
    "/gastos/<int:gasto_id>/editar",
    methods=["GET", "POST"]
)
def editar_gasto(gasto_id):
    """Muestra y procesa el formulario para editar un gasto"""
    gasto = obtener_gasto(gasto_id)

    if gasto is None:
        abort(404)

    categorias = listar_categorias()

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "")
        monto_texto = request.form.get("monto", "")
        fecha = request.form.get("fecha", "")
        categoria = request.form.get("categoria", "")

        datos, errores = validar_datos_gasto(
            descripcion, monto_texto, fecha, categoria
        )

        if not errores:
            try:
                actualizado = actualizar_gasto(
                    gasto_id, **datos
                )
            except psycopg2.errors.ForeignKeyViolation:
                errores.setdefault("categoria", []).append(
                    "La categoría seleccionada no existe. "
                    "Selecciona otra categoría."
                )
            else:
                if not actualizado:
                    abort(404)

                return redirect(
                    url_for("detalle_gasto", gasto_id=gasto_id)
                )

        errores_lista = aplanar_errores(errores)

        return render_template(
            "formulario_gasto.html",
            errores=errores_lista,
            descripcion=descripcion,
            monto=monto_texto,
            fecha=fecha,
            categoria=categoria,
            categorias=categorias,
            modo_edicion=True
        )

    return render_template(
        "formulario_gasto.html",
        descripcion=gasto["descripcion"] or "",
        monto=gasto["monto"],
        fecha=gasto["fecha"],
        categoria=str(gasto["categoria_id"]),
        categorias=categorias,
        modo_edicion=True
    )


@app.route(
    "/gastos/<int:gasto_id>/eliminar",
    methods=["GET", "POST"]
)
def confirmar_eliminar_gasto(gasto_id):
    """Confirma y elimina un gasto."""
    if request.method == "POST":
        eliminado = eliminar_gasto(gasto_id)

        if not eliminado:
            abort(404)

        return redirect(url_for("mostrar_gastos"))

    gasto = obtener_gasto(gasto_id)

    if gasto is None:
        abort(404)

    return render_template(
        "confirmar_eliminacion.html",
        gasto=gasto
    )


@app.route("/categorias/<int:categoria_id>/eliminar", methods=["POST"])
def eliminar_categoria_ruta(categoria_id):
    """Elimina una categoría y da mensaje de error si tiene gastos"""
    try:
        eliminada = eliminar_categoria(categoria_id)
    except psycopg2.errors.ForeignKeyViolation:
        error = (
            "No se puede eliminar esta categoría porque tiene "
            "gastos asociados. Primero debes cambiarles la categoría "
            "o eliminar esos gastos"
        )
        categorias = listar_categorias_con_cantidad_gastos()

        return render_template(
            "categorias.html",
            categorias=categorias,
            error=error,
            nombre=""
        )

    if not eliminada:
        abort(404)

    return redirect(url_for("mostrar_categorias"))


@app.route("/reporte")
def mostrar_reporte():
    """Muestra el reporte de los gastos"""
    totales = listar_totales_por_categoria()
    promedio = obtener_promedio_gastos()

    categorias_mayor_gasto = obtener_categorias_mayor_gasto(totales)

    return render_template(
        "reporte.html",
        totales=totales,
        promedio=promedio,
        categorias_mayor_gasto=categorias_mayor_gasto
    )


@app.route("/api/gastos", methods=["GET"])
def obtener_gastos_api():
    """Devuelve los gastos en JSON, con opción de filtrar por mes."""
    mes = request.args.get("mes", "")

    if mes:
        inicio, fin = obtener_rango_fechas(mes)

        if inicio is None:
            return respuesta_error(
                "El mes seleccionado no es válido. Usa el formato AAAA-MM.",
                400
            )

        gastos = listar_gastos_por_rango(inicio, fin)
    else:
        gastos = listar_gastos()

    datos = [gasto_a_diccionario(gasto) for gasto in gastos]

    return jsonify(datos), 200


@app.route("/api/gastos/<int:gasto_id>", methods=["GET"])
def obtener_gasto_api(gasto_id):
    """Devuelve un gasto específico en formato JSON"""
    gasto = obtener_gasto(gasto_id)

    if gasto is None:
        return respuesta_error(
            "El gasto no existe",
            404
        )

    datos = gasto_a_diccionario(gasto)

    return jsonify(datos), 200


@app.route("/api/categorias", methods=["GET"])
def obtener_categorias_api():
    """Devuelve todas las categorías en formato JSON"""
    categorias = listar_categorias()

    return jsonify(categorias), 200


@app.route("/api/reporte", methods=["GET"])
def obtener_reporte_api():
    """Devuelve el reporte de gastos en formato JSON"""
    totales = listar_totales_por_categoria()
    promedio = obtener_promedio_gastos()

    categorias_mayor_gasto = obtener_categorias_mayor_gasto(totales)

    datos_totales = [
        total_a_diccionario(total) for total in totales
    ]

    datos_categorias_mayor_gasto = [
        total_a_diccionario(categoria)
        for categoria in categorias_mayor_gasto
    ]

    promedio_json = float(promedio) if promedio is not None else None

    return jsonify({
        "totales": datos_totales,
        "categorias_mayor_gasto": datos_categorias_mayor_gasto,
        "promedio": promedio_json
    }), 200


@app.route("/api/gastos", methods=["POST"])
def crear_gasto_api():
    """Crea un gasto y devuelve sus datos en formato JSON."""
    datos, error = obtener_datos_json()

    if error is not None:
        return error

    datos_validados, errores = validar_datos_gasto(
        datos.get("descripcion"),
        datos.get("monto"),
        datos.get("fecha"),
        datos.get("categoria")
    )

    if errores:
        return respuesta_error(
            "Los datos del gasto no son válidos.",
            400,
            errores
        )

    try:
        gasto_id = crear_gasto(
            datos_validados["descripcion"],
            datos_validados["monto"],
            datos_validados["fecha"],
            datos_validados["categoria_id"]
        )

        gasto = obtener_gasto(gasto_id)

        return jsonify(gasto_a_diccionario(gasto)), 201

    except ForeignKeyViolation:
        return respuesta_error(
            "La categoría seleccionada no existe.",
            400
        )


@app.route("/api/gastos/<int:gasto_id>", methods=["PUT"])
def actualizar_gasto_api(gasto_id):
    """Actualiza un gasto y devuelve sus datos en formato JSON."""
    datos, error = obtener_datos_json()

    if error is not None:
        return error

    gasto = obtener_gasto(gasto_id)

    if gasto is None:
        return respuesta_error(
            "El gasto no existe",
            404
        )

    datos_validados, errores = validar_datos_gasto(
        datos.get("descripcion"),
        datos.get("monto"),
        datos.get("fecha"),
        datos.get("categoria")
    )

    if errores:
        return respuesta_error(
            "Los datos del gasto no son válidos.",
            400,
            errores
        )

    try:
        actualizado = actualizar_gasto(
            gasto_id,
            datos_validados["descripcion"],
            datos_validados["monto"],
            datos_validados["fecha"],
            datos_validados["categoria_id"]
        )

    except ForeignKeyViolation:
        return respuesta_error(
            "La categoría seleccionada no existe.",
            400
        )

    if not actualizado:
        return respuesta_error(
            "El gasto no existe",
            404
        )

    gasto_actualizado = obtener_gasto(gasto_id)

    return jsonify(gasto_a_diccionario(gasto_actualizado)), 200


@app.route("/api/gastos/<int:gasto_id>", methods=["DELETE"])
def eliminar_gasto_api(gasto_id):
    """Elimina un gasto y devuelve una respuesta sin contenido."""
    eliminado = eliminar_gasto(gasto_id)

    if not eliminado:
        return respuesta_error(
            "El gasto no existe",
            404
        )

    return "", 204


@app.route("/api/categorias", methods=["POST"])
def crear_categoria_api():
    """Crea una categoría y devuelve sus datos en formato JSON."""
    datos, error = obtener_datos_json()

    if error is not None:
        return error

    nombre, errores = validar_nombre_categoria(
        datos.get("nombre")
    )

    if errores:
        return respuesta_error(
            "Los datos de la categoría no son válidos.",
            400,
            errores
        )

    try:
        categoria_id = crear_categoria(nombre)
    except UniqueViolation:
        return respuesta_error(
            (
                "Ya existe una categoría con ese nombre. "
                "Usa un nombre diferente."
            ),
            409
        )

    return jsonify({
        "id": categoria_id,
        "nombre": nombre
    }), 201


@app.route("/api/categorias/<int:categoria_id>", methods=["DELETE"])
def eliminar_categoria_api(categoria_id):
    """Elimina una categoría y devuelve una respuesta sin contenido."""
    try:
        eliminada = eliminar_categoria(categoria_id)
    except ForeignKeyViolation:
        return respuesta_error(
            (
                "No se puede eliminar la categoría porque tiene "
                "gastos asociados. Elimina o reasigna esos gastos "
                "antes de intentarlo nuevamente."
            ),
            409
        )

    if not eliminada:
        return respuesta_error(
            "La categoría no existe",
            404
        )

    return "", 204
