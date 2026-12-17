DIA 60
Tabla categorias

SERIAL en id: lo usé para que el id se genere solo cada vez que agrego una categoría.

VARCHAR(100) en nombre: permite guardar nombres de hasta 100 caracteres, que es más que suficiente para mis categorías.

NOT NULL en nombre: evita que una categoría se quede sin nombre.

UNIQUE en nombre: evita que se repita el nombre de una categoría.

CHECK (TRIM(nombre) <> ''): evita que el nombre esté vacío o tenga solamente espacios, porque NOT NULL no evita eso.

Tabla gastos

SERIAL en id: hace que cada gasto tenga su propio id, que después puedo usar para buscarlo, editarlo o eliminarlo.

VARCHAR(200) en descripcion, sin NOT NULL: permite escribir una descripción de hasta 200 caracteres, pero no es obligatorio llenarla porque puedo registrar un gasto sin descripción.

NUMERIC(10,2) en monto: lo elegí porque guarda los números de forma exacta, algo importante cuando trabajo con dinero. Con FLOAT pueden aparecer pequeñas diferencias en los decimales, como me pasó con 23.759999999999998.

NOT NULL en monto: evita que se registre un gasto sin monto.

CHECK (monto > 0): evita que el monto sea cero o negativo, porque un gasto debe tener una cantidad mayor que cero.

DATE NOT NULL en fecha: guarda la fecha del gasto sin necesitar la hora y obliga a poner una fecha.

INTEGER en categoria_id: sirve para guardar el id de la categoría a la que pertenece el gasto.

NOT NULL en categoria_id: hace que todos los gastos tengan una categoría.

REFERENCES categorias(id): hace que la categoría elegida exista de verdad y evita relacionar un gasto con un id que no existe.

Decisiones del archivo esquema.sql

DROP TABLE IF EXISTS: lo puse para poder ejecutar el archivo desde cero sin errores si las tablas ya existen, pero también borra los datos anteriores. Solo debo ejecutarlo cuando quiera reiniciar la base de datos de prueba; cuando la aplicación ya tenga gastos reales, no debo ejecutarlo porque perdería esos datos.

Primero elimino gastos y después categorias: porque los gastos dependen de las categorías y no puedo eliminar primero la tabla de la que dependen.

Primero creo categorias y después gastos: porque necesito que exista la tabla de categorías antes de relacionarla con los gastos.

Inserto primero las categorías y después los gastos: porque los gastos necesitan los ids de las categorías para poder relacionarse correctamente.

Decisiones de las consultas

ORDER BY fecha DESC, id DESC: ordeno los gastos por fecha, del más reciente al más antiguo. Si dos tienen la misma fecha, uso el id para decidir cuál aparece primero.

Uso un rango de fechas en vez de EXTRACT: así puedo buscar los gastos de un mes y año específicos, desde el primer día hasta antes del primer día del siguiente mes, sin tener que calcular cuántos días tiene cada mes.

Uso LEFT JOIN para el total por categoría: porque quiero que aparezcan todas las categorías, incluso las que todavía no tienen gastos.

COALESCE(SUM(gastos.monto), 0): cuando una categoría no tiene gastos, SUM devuelve NULL. Si ordeno los totales de mayor a menor, ese NULL puede aparecer primero, en vez de quedar debajo de los totales positivos. Además, Flask recibiría None en lugar de un número. Con COALESCE hago que el total sea 0 y evito esos problemas.


DIA 61
Un servidor web es un programa que recibe las peticiones del navegador y le devuelve una respuesta. En mi proyecto estoy usando Flask para eso.

¿Qué pasa cuando entro a una URL?

Escribo http://127.0.0.1:5000/gastos en el navegador y presiono Enter.

El navegador envía una petición al servidor usando el método GET, porque quiero consultar una página.

Flask recibe la petición y revisa qué ruta se está solicitando. Como existe /gastos, busca la función que tiene asociada, que en este caso es mostrar_gastos().

Se ejecuta esa función y devuelve el texto usando return.
Si todo sale bien, Flask envía el código 200 junto con la respuesta al navegador para indicar que la petición se procesó correctamente. La terminal solamente registra ese código

El navegador recibe la respuesta y muestra el texto en la página.

¿Y si algo sale mal?

Si entro a una ruta que no existe, aparece el código 404, porque Flask no encuentra esa ruta.

Si ocurre un error en el código de Python, aparece el código 500, porque el servidor no pudo completar la petición.

¿Porque no se usa debug en produccion ?Porque --debug puede mostrar mi código, rutas de mi PC y datos sensibles. Además, alguien podría ejecutar código en mi servidor. Solo debo usarlo mientras desarrollo, nunca en producción.


DÍA 62 

62.5: ¿Cuándo se convierten las etiquetas de Jinja en HTML?

Las etiquetas de Jinja se procesan en el servidor cuando Flask ejecuta render_template(). Jinja reemplaza las variables y ejecuta los bucles y condiciones, generando HTML normal. El navegador nunca ve las etiquetas de Jinja porque recibe el HTML ya procesado por Flask.

Decisiones del proyecto

Mismas claves que las columnas de la base de datos: la lista de prueba utiliza id, descripcion, monto, fecha y categoria porque después será reemplazada por los datos de PostgreSQL. Así no tendré que cambiar la plantilla cuando conecte la base de datos.

Cabecera fuera del bucle y filas dentro: la cabecera se escribe una sola vez porque los nombres de las columnas no cambian. Las filas van dentro del for porque necesito generar una por cada gasto de la lista.

Tabla completa dentro del else: coloqué toda la tabla dentro del else porque solo debe mostrarse cuando existen gastos. Si no hay ninguno, se muestra el mensaje correspondiente y no una tabla vacía con su cabecera.

Día 63 

Redirección después de POST

Uso `redirect()` después de registrar un gasto porque, si devuelvo directamente la plantilla de la lista, al actualizar con F5 el navegador puede repetir el `POST` y registrar el mismo gasto otra vez. Con la redirección, el navegador recibe una nueva URL y realiza una petición `GET`, evitando ese problema.

63.6

Uso `url_for()` para generar las URL a partir del nombre de las funciones de las rutas, en lugar de escribirlas manualmente. Así, si cambio una dirección, los enlaces se actualizan automáticamente. Su costo es que, si renombro una función y olvido actualizar su referencia en `url_for()`, Flask produce un `BuildError` y responde con un error 500. Aunque interrumpe la petición, es mejor que un 404 por una URL antigua, porque señala que hay una referencia incorrecta en el código y permite localizarla.

Decisiones del proyecto

- Uso `len(gastos) + 1` para generar los ID temporalmente porque todavía trabajo con una lista en memoria. Puede repetir identificadores si elimino elementos, por eso más adelante PostgreSQL generará los ID automáticamente.
- Uso `.get()` para `descripcion` porque es opcional y puede no enviarse. Para los campos obligatorios uso corchetes porque necesito acceder directamente a ellos y detectar si falta alguna clave.
- Uso `select` para la categoría porque limita las opciones a las categorías disponibles y evita que el usuario escriba nombres diferentes para una misma categoría.

DÍA 64 

Uso base.html y herencia porque las tres páginas comparten la misma estructura. Así evito repetir el DOCTYPE, head, body, la navegación y el footer. Cada plantilla hija solo completa los bloques titulo y contenido.

Uso static/ al lado de app.py porque Flask busca los archivos estáticos desde esa ubicación por defecto, igual que busca las plantillas dentro de templates/. Así puede encontrar el CSS mediante url_for('static', filename='estilos.css').

Uso abort(404) cuando un gasto no existe porque el código 404 indica que el recurso solicitado no fue encontrado. Devolver solamente un texto con código 200 sería incorrecto, ya que comunicaría que la solicitud fue exitosa.

Uso gasto_id - 1 como solución temporal porque las posiciones de las listas empiezan en 0, mientras que los ID de mis gastos empiezan en 1. Esta resta deja de ser confiable si se elimina un gasto, porque las posiciones cambian, pero los ID de los demás no. Es un problema parecido a len(gastos) + 1: después de eliminar un gasto, se podría generar un ID que ya existe. Más adelante se debe buscar por el ID real.

Uso default('Sin descripción', true) porque la descripción es opcional y, cuando se envía vacía, llega como '' en lugar de None. El segundo argumento true hace que Jinja también reemplace los valores vacíos, mostrando un texto alternativo.

DÍA 65 

Los gastos se pierden al reiniciar Flask porque están guardados en una lista de Python que vive en memoria y no en un archivo o base de datos. Por eso, al iniciar nuevamente la aplicación, la lista vuelve a sus cinco gastos iniciales.

Uso validaciones en el servidor aunque el navegador también valide, porque las restricciones del HTML se pueden modificar o quitar desde el inspector. La validación debe estar en las tres capas: navegador, servidor y base de datos.

Uso una lista errores para reunir todos los problemas encontrados y mostrarlos juntos, porque así el usuario puede corregirlos todos en un solo intento, sin tener que enviar el formulario varias veces.

Devuelvo el formulario con los datos ingresados cuando hay errores, en lugar de redirigir, porque así el usuario no tiene que volver a escribir todo.

Paso monto_texto a la plantilla en lugar de monto, porque conserva exactamente lo que escribió el usuario, incluso si no se puede convertir a número.

DIA 66 
Las credenciales no van directamente en el código porque podrían quedar expuestas al compartir el proyecto o subirlo a GitHub. Por eso uso .env para guardar los datos de conexión separados del código.

.env.example sirve como plantilla para indicar qué variables necesita el proyecto sin mostrar los valores reales. Así, otra persona puede crear su propio .env y completar sus credenciales.
- port en psycopg2.connect(): lo especifico porque tengo dos servidores PostgreSQL y pueden usar puertos distintos. Si no lo indico, la conexión intenta usar el puerto predeterminado 5432, aunque la base de datos esté en el servidor que usa 5433.

- .env en .gitignore antes de crearlo: lo agrego primero para evitar que Git registre el archivo desde el momento en que lo cree. Así, las credenciales reales quedan fuera del repositorio y no corro el riesgo de subirlas por accidente.

DÍA 67 

Inyección SQL

En la búsqueda de productos escribí `' OR '1'='1` como si fuera un nombre de producto, pero el SQL terminó convirtiéndose en:

SELECT * FROM productos WHERE nombre = '' OR '1'='1'

La primera comilla que aparece en el SQL la puso el código, antes de insertar lo que escribió el usuario. La primera comilla de mi entrada cerró esa cadena y las demás permitieron agregar la condición `'1'='1`. La última comilla del SQL también la agregó el código, porque estaba después de `{nombre}` en el f-string.

El `WHERE` terminó siendo verdadero para todas las filas porque `'1'='1'` siempre se cumple. Al estar unido con `OR`, ya no importaba si el nombre del producto coincidía o no.

El error fue construir el SQL insertando directamente lo que escribe el usuario mediante un f-string, en vez de pasar los valores por separado.

Decisiones

Usar siempre consultas parametrizadas con `%s` y los valores aparte:porque así la entrada del usuario se interpreta como un dato y no como parte del SQL. Para un solo valor se usa una tupla con coma, por ejemplo `(nombre,)`.

Ejecutar `conexion.commit()` después de escribir en la base de datos:porque confirma los cambios de la transacción y permite que queden guardados. Si se cierra la conexión sin confirmar, PostgreSQL deshace los cambios pendientes mediante un `ROLLBACK`.

Día 68

Separar `app.py` y `db.py`

`app.py` se encarga de las rutas y de mostrar la información, mientras que `db.py` contiene las consultas SQL. Es parecido a separar el cálculo de la impresión que vimos en el Día 27: cada parte tiene una responsabilidad y se puede modificar sin afectar tanto a la otra.

Además, puedo probar las funciones de `db.py` directamente sin abrir el navegador, como hicimos hoy. También es más fácil revisar y detectar errores en las consultas SQL porque están todas en un mismo archivo, sin tener que buscarlas entre las rutas de `app.py`.

Decisiones del código
- Uso `try`/`finally` junto con `with conexion` porque este último administra la transacción, pero no cierra la conexión. El `finally` asegura que se cierre incluso si ocurre un error.
- Dejo `load_dotenv()` fuera de la función porque no hace falta leer el `.env` cada vez que creo una conexión.
- Uso un cursor normal en `crear_gasto()` porque solo inserta datos y no necesita devolver diccionarios.
- Dejo comentada la prueba de `crear_gasto()` porque cada ejecución agrega otro gasto a la base de datos y no quiero acumular registros de prueba.

DÍA 69

- Reemplazo la lista de gastos en memoria por consultas a PostgreSQL. Ahora `/gastos` utiliza `listar_gastos()` y el detalle utiliza `obtener_gasto(gasto_id)`. Para mostrar un 404 cuando el gasto no existe, compruebo si el resultado es `None`.
- Antes, en el Día 65.4, los gastos estaban guardados en una lista de Python, que vivía en la memoria del proceso de Flask. Al detener el servidor, esa memoria se perdía. Ahora los datos viven en PostgreSQL, que funciona como un proceso independiente. Al detener Flask, PostgreSQL sigue funcionando y conserva los registros.
- En el `select` envío el ID de la categoría como `value` porque `crear_gasto()` recibe `categoria_id` y la tabla `gastos` guarda ese ID como clave foránea. Así puedo cambiar el nombre de una categoría sin modificar los gastos relacionados.
- Uso el filtro `|string` al comparar `categoria` con `categoria_item.id` porque el formulario devuelve el ID como texto (`str`), mientras que PostgreSQL devuelve el ID como entero (`int`). Así se comparan correctamente y se mantiene seleccionada la categoría cuando el formulario vuelve a mostrarse después de un error.
- Elimino la lista global de gastos aunque eso provoque un `NameError` en las rutas que todavía la utilizan, porque así puedo detectar qué partes faltan adaptar a PostgreSQL. Es mejor mostrar un error que aparentar que se guardó un gasto cuando solo se agregó a una lista temporal.
- Uso `NULL` en vez de `''` para representar una descripción vacía, porque `COUNT(descripcion)` ignora los valores `NULL`, pero cuenta las cadenas vacías como si fueran datos. Además, para encontrar los gastos sin descripción basta con `WHERE descripcion IS NULL`, en lugar de tener que comprobar ambas formas con `OR`.
- Hago la conversión de `''` a `None` en `app.py` porque es la capa que recibe y prepara los datos del formulario antes de enviarlos a `db.py`. Utilizo `strip()` para eliminar espacios y el valor predeterminado `""` en `.get()` para evitar errores si el campo no llega. Así, una descripción vacía o con solo espacios termina guardándose como `NULL` en PostgreSQL.

## Día 70

**70.4 – Cierre de conexiones**

Revisé las cuatro funciones de `db.py` y ninguna deja conexiones abiertas. Si `obtener_conexion()` falla, la línea está fuera del `try`, así que no existe una conexión que cerrar y el `finally` no se ejecuta. Si la conexión se obtiene correctamente, el `finally` la cierra incluso cuando ocurre un error durante la consulta. Por eso no fue necesario corregir nada.

**70.5 – Recorrido completo de un gasto**

Cuando el usuario completa el formulario y presiona "Guardar", primero el navegador revisa las validaciones HTML, como los campos obligatorios y el tipo de dato de los campos. Si pasan, envía los datos mediante una petición POST a Flask.

Flask recibe los datos en `nuevo_gasto`. Limpia los espacios de la descripción y, si queda vacía, la convierte en `None`. También recibe el monto y la fecha, y valida que el monto sea numérico y mayor que cero, que exista una fecha y que se haya seleccionado una categoría. La categoría se conserva como texto en `categoria` para poder mantener la selección en el formulario, pero se convierte a entero en `categoria_id` para enviarla a la base de datos.

Si las validaciones pasan, Flask llama a `crear_gasto`. Esta función obtiene una conexión a PostgreSQL, abre un cursor y ejecuta un `INSERT` con los valores separados de la consulta mediante `%s`.

PostgreSQL revisa que los datos cumplan las restricciones de la tabla, como los tipos de datos, los valores obligatorios, el monto positivo y que `categoria_id` corresponda a una categoría existente. También genera el `id` automáticamente mediante la secuencia asociada a la columna. Si todo está correcto, inserta la fila.

La transacción se confirma cuando se sale correctamente de `with conexion`: el administrador de contexto de psycopg2 hace el `commit()` automáticamente. Si ocurre una excepción, hace `rollback()`. Finalmente, el bloque `finally` cierra la conexión. Flask redirige al usuario a la lista de gastos.

**Decisiones del día**

- Uso un manejador global para `OperationalError` porque hay cinco llamadas desde las rutas que pueden necesitar una conexión a PostgreSQL. Así no tengo que repetir un `try/except` en cada llamada. Devuelve un 503 porque la base de datos no está disponible temporalmente. En este caso no necesito conservar los datos del formulario, a diferencia de un error al guardar una categoría inexistente.
- Uso `app.logger.error` para registrar el error en la terminal y poder revisar qué ocurrió sin mostrar detalles internos al usuario.
- Manejo `ForeignKeyViolation` dentro de `nuevo_gasto` porque así puedo mostrar nuevamente el formulario y conservar los datos que el usuario había ingresado, además de permitirle seleccionar otra categoría.
- Mantengo `categoria` y `categoria_id` por separado porque `categoria` conserva el valor recibido del formulario para volver a mostrar la selección, mientras que `categoria_id` contiene el entero que necesita PostgreSQL.
- Dejo `conexion = obtener_conexion()` fuera del `try` porque, si falla, no existe una conexión que cerrar y el `finally` no se ejecuta. Si estuviera dentro, habría que comprobar que la variable tenga una conexión antes de cerrarla para evitar un `UnboundLocalError`.

DIA 71
**Filtro `default` de Jinja**

`default('Sin descripción')` reemplaza los valores indefinidos, pero no reemplaza `None` ni una cadena vacía (`''`).

`default('Sin descripción', true)` también reemplaza los valores falsos, como `None`, `''`, `False` y `0`.

En mi proyecto, cuando la descripción está vacía, Flask la convierte en `None` y PostgreSQL guarda `NULL`. Al recuperar el gasto, Jinja recibe `None`. Por eso uso `default('Sin descripción', true)` para mostrar el texto alternativo.

DÍA 72

- **Validación compartida:** reutilizo `validar_datos_gasto()` en las rutas de creación y edición para no repetir las mismas validaciones y mantener el mismo comportamiento en ambos formularios.

- **Uso de `**datos`:** al llamar a `actualizar_gasto(gasto_id, **datos)`, paso los valores del diccionario como argumentos con nombre. Elegí esta opción porque las claves de `datos` coinciden con los parámetros de la función y evita escribir cada argumento por separado. Como desventaja, si una clave no coincide con un parámetro o sobra una clave, se puede producir un `TypeError`. Con argumentos explícitos el código sería más largo, pero también más claro al mostrar qué valor se envía.

- **Retorno de `actualizar_gasto()`:** devuelve un booleano usando `cursor.rowcount`. Devuelve `True` si se actualizó una fila y `False` si no encontró ninguna. Esto permite detectar si el gasto fue eliminado por otra persona antes de guardar los cambios.

- **Uso de `try`, `except` y `else`:** utilizo `try` para intentar actualizar el gasto y `except` para capturar `ForeignKeyViolation` si la categoría ya no existe. El `else` se ejecuta cuando no ocurre esa excepción, por lo que ahí compruebo si se actualizó alguna fila y redirijo al detalle.

- **Redirección después de editar:** elegí redirigir al detalle del gasto en lugar de volver a la lista. Como la lista está ordenada por fecha, al cambiar la fecha el gasto puede cambiar de posición. Desde el detalle puedo comprobar directamente los datos actualizados sin tener que buscarlo nuevamente.

- **Variable `modo_edicion`:** paso `False` al crear un gasto y `True` al editarlo. Así puedo reutilizar el mismo formulario y cambiar el título de la pestaña, el encabezado y el texto del botón sin duplicar la plantilla.

- **Renombre de la plantilla:** cambié `nuevo_gasto.html` por `formulario_gasto.html` porque ahora se utiliza tanto para crear como para editar gastos. El nuevo nombre representa mejor su función y actualicé las cuatro llamadas a `render_template()`.

DÍA 73
No es recomendable eliminar un gasto usando un enlace GET porque hay programas que visitan enlaces automáticamente, como los bots de Google, las vistas previas de WhatsApp y Telegram, o el propio navegador cuando precarga páginas. Si la eliminación funcionara con GET, alguno de esos programas podría visitar el enlace y borrar un gasto sin que el usuario lo haya solicitado. Por eso se usa POST para realizar acciones que modifican o eliminan información.

- Uso GET y POST en la misma ruta de eliminación porque GET solo muestra la página de confirmación y POST realiza la eliminación. Así, si un bot o navegador visita el enlace automáticamente, no borra ningún gasto.
- La página de confirmación muestra los datos del gasto para comprobar que estoy eliminando el registro correcto.
- El botón Cancelar vuelve al detalle del gasto porque permite salir de la confirmación sin modificar ni eliminar nada.
- Uso un formulario POST para confirmar la eliminación porque es una acción que modifica los datos de la base de datos.

DÍA 74

- Agregué un índice único sobre `LOWER(nombre)` para evitar que se registren categorías repetidas con diferentes mayúsculas y minúsculas, como "Comida" y "comida". En Flask uso `strip()` para quitar los espacios al inicio y al final, pero la comparación sin distinguir mayúsculas la hace el índice de la base de datos. Es importante tener la restricción en la base porque así se evitan duplicados incluso si llegan dos solicitudes al mismo tiempo.
- Antes de crear el índice tuve que eliminar una categoría duplicada porque ya existían "Comida" y "comida". En realidad, borré "comida" directamente sin consultar primero si tenía gastos asociados. Lo correcto habría sido revisar sus gastos con un `SELECT`, reasignarlos a "Comida" y recién después eliminar la categoría duplicada.
- Al crear una categoría guardo el nombre usando `strip()` y no solamente lo valido, porque así elimino los espacios al inicio y al final. Si solo compruebo el resultado de `strip()` pero guardo el texto original, podrían quedar nombres con espacios que se consideren diferentes.
- Creé una función aparte para contar los gastos de cada categoría, en lugar de modificar `listar_categorias()`, porque los formularios de gastos solo necesitan el ID y el nombre para llenar el `select`. Así no cambio la información que esperan las otras partes del proyecto.
- Usé `LEFT JOIN` para que también aparezcan las categorías que todavía no tienen gastos y `COUNT(g.id)` en lugar de `COUNT(*)`, porque cuando no hay gastos la fila de la categoría sigue apareciendo en el resultado del `LEFT JOIN`. `COUNT(*)` contaría esa fila como 1, mientras que `COUNT(g.id)` devuelve 0 porque el ID del gasto es `NULL`.
- En el mensaje de categoría duplicada terminé usando un texto general: "Ya existe una categoría con ese nombre". No incluí el nombre escrito por el usuario. Aprendí que, si se quisiera mostrar ese nombre mediante un f-string en `{{ error }}`, Jinja aplicaría escape automático al mostrarlo en HTML y evitaría que una etiqueta como `<script>` se ejecute como código. Esto funciona siempre que no se desactive el escape con `safe`.

DÍA 75
Para filtrar los gastos por mes usé <input type="month">, porque permite seleccionar el año y el mes en un solo parámetro con formato YYYY-MM. También creé una función aparte, listar_gastos_por_rango(inicio, fin), en lugar de agregar un parámetro opcional y armar una consulta SQL dinámica. Así cada función tiene una consulta definida y evito los riesgos de construir SQL dinámico que vimos en el Día 67.

- Cuando el mes recibido no es válido, decidí mostrar un mensaje en la propia página y responder con el código HTTP 400, en lugar de usar `abort(400)`, porque así puedo mostrar el error con mi plantilla y mantener el formulario visible.

Para el reporte calculé los totales directamente en PostgreSQL, porque si hubiera 500 000 gastos, solo viajaría el resultado a Flask en vez de traer todas las filas para sumarlas en Python. También calculé el promedio por gasto con AVG(monto) y ROUND(..., 2), porque quiero saber cuánto se gasta normalmente en cada registro. No elegí el promedio de los totales por categoría porque una categoría sin gastos, cuyo total aparece como cero por COALESCE, podría bajar ese promedio y dar una idea equivocada.

- Para mostrar la categoría con mayor gasto reutilicé la lista de totales, que ya está ordenada de mayor a menor. Si varias categorías tienen el mismo total máximo, las muestro todas para no dejar fuera los empates. Cuando no hay gastos, `AVG` devuelve `NULL`, que Python recibe como `None`; por eso muestro un mensaje y no indico una categoría ganadora cuando la base está vacía.


Día 76

- Revisé los archivos de `registro_gastos/`. Decidí borrar `prueba_conexion.py` porque `db.py` ya permite probar la conexión desde su bloque `__main__`. También eliminé `consultas.sql` porque las consultas actuales ya están en `db.py` y mantener dos versiones podía causar confusiones. Quité `requirement.txt` porque es un duplicado con el nombre incorrecto; conservé `requirements.txt`. `__pycache__/` se puede borrar porque Python lo genera nuevamente. En cambio, conservé `venv/` y `.env` solo en mi máquina: el primero contiene las dependencias del entorno virtual y el segundo mis credenciales, por lo que no debo compartirlos.

En db.py conservé el bloque __main__ para probar funciones directamente sin abrir Flask ni el navegador. Ahí puedo comprobar listar_categorias y listar_gastos. Para probar obtener_gasto, entendí que después de ejecutar esquema.sql el ID 1 de gastos existe siempre porque el esquema inserta ese gasto, mientras que el ID 0 nunca se genera porque los IDs SERIAL empiezan desde 1.

- Decidí dividir las notas: las prácticas anteriores al Día 60 se quedan en `fase2b/NOTAS.MD` y las decisiones relacionadas con el proyecto, desde el Día 60, pasan a `registro_gastos/NOTAS.md`. Así, quien revise la aplicación encontrará documentación sobre el proyecto sin tener que leer mis prácticas anteriores. La bitácora se queda aparte porque registra mi proceso de aprendizaje y mis errores.

Conservé el nombre mostrar_categorias en la ruta de app.py. Preferí mantenerlo porque la ruta sigue encargándose de mostrar el listado y el nombre continúa describiendo su función principal.


Día 77 – Auditoría de seguridad

## Revisión del proyecto

**1. Consultas SQL**

Revisé las 12 llamadas a `execute()` de `db.py`: 5 son consultas fijas y 7 reciben datos mediante parámetros `%s`. No se construye el SQL uniendo directamente los datos del usuario.

**2. Contraseña de PostgreSQL**

La contraseña no está escrita directamente en el código Python. Los 4 archivos que la utilizan la leen mediante `os.environ`. La contraseña está en `.env` y este archivo se mantiene fuera de Git.

**3. Formularios**

Revisé los 4 formularios POST de las plantillas y comprobé que los datos también se validan en Flask, no solamente en el navegador. Los formularios de eliminación no tienen campos: el ID se recibe desde la URL.

**4. Eliminaciones**

La eliminación de gastos funciona correctamente: el GET solamente muestra la página de confirmación y no borra nada. El borrado se realiza mediante POST.

En las rutas de eliminación, el conversor `<int:...>` comprueba que el ID sea un entero. La existencia del registro se comprueba después de ejecutar el `DELETE`, revisando `rowcount`. En el caso de las categorías, PostgreSQL impide eliminarlas si todavía tienen gastos relacionados mediante la clave foránea.

**5. Errores y modo debug**

Revisé los manejadores de errores y comprobé que `app.py` no configura `debug`. También comprobé que la aplicación se ejecuta sin utilizar `--debug`, para evitar que Flask muestre trazas de Python al usuario.

**6. Redirecciones después del POST**

Las 5 rutas POST redirigen después de completar correctamente la operación. También probé crear un gasto y actualizar la página con F5: no se duplicó el registro.

**7. IDs de las rutas**

Probé las 4 rutas que reciben IDs usando el ID `0`, que no existe en la base de datos. Las rutas respondieron con 404 y no realizaron operaciones sobre registros inexistentes.

## Ataques al formulario de gastos

Durante las pruebas modifiqué los datos desde el inspector del navegador para comprobar si Flask realmente los validaba.

1. **Fecha inválida:** envié `hola` como fecha. Antes, Flask solo comprobaba que no estuviera vacía y PostgreSQL respondía con `InvalidDatetimeFormat`. Se corrigió usando `date.fromisoformat()` para validar la fecha antes de guardarla.

2. **Monto demasiado grande:** envié `99999999999`. PostgreSQL respondió con `NumericValueOutOfRange` porque superaba el límite de `NUMERIC(10, 2)`. Se agregó la validación del máximo en Flask.

3. **Descripción demasiado larga:** envié 300 caracteres, aunque la columna solo permite 200. PostgreSQL respondió con `StringDataRightTruncation`. Se agregó la validación de longitud en Flask y `maxlength="200"` al campo del formulario. El límite del navegador no reemplaza la validación del servidor.

4. **Monto NaN:** comprobé que `float("nan")` podía pasar las comparaciones y llegar a la base de datos. Esto dañaba los totales de su categoría porque las operaciones con NaN también devolvían NaN. Eliminé el registro de prueba y corregí la validación usando `Decimal` e `is_finite()`.

5. **Demasiados decimales:** probé el caso `0.001`. PostgreSQL podía redondearlo a `0.00` y rechazarlo por la restricción `CHECK (monto > 0)`. Se agregó una validación para no aceptar más de dos decimales significativos.

Para los montos elegí usar `Decimal` en vez de `float`, porque permite trabajar con mayor precisión. También uso `.normalize()` antes de revisar el exponente: así se aceptan valores como `12.300`, que equivalen a `12.30`, pero se rechazan valores como `12.345`.

## Decisiones y riesgos aceptados

- Acepté mantener una contraseña débil para la base de datos local porque es un proyecto de aprendizaje y no está pensado para producción. Esto no sería adecuado para una aplicación publicada.
- Las categorías se pueden eliminar sin una confirmación adicional. Por ahora lo acepto porque la operación requiere POST y PostgreSQL impide borrar categorías que todavía tienen gastos relacionados.
- La confirmación de eliminación de gastos se mantiene mediante GET para mostrar la página, pero el borrado nunca se ejecuta con GET.

## Resultado final

Se completaron las revisiones de SQL, contraseña, formularios, eliminaciones, errores, redirecciones e IDs. También se corrigieron y probaron las validaciones de fecha, monto, descripción, NaN y decimales.

Pendiente: corregir el botón que aparece sin texto.

DÍA 78
Decidí quitar el comando `git clone` de la instalación actual porque el proyecto todavía no está publicado en GitHub. No tenía una URL real que pudiera usar otra persona. Por ahora, las instrucciones indican obtener la carpeta del proyecto localmente. Cuando lo publique en un repositorio, podré agregar el comando de clonación.


DÍA 79
## Cómo funciona

El recorrido de un gasto tiene dos viajes: primero se guarda y después se muestra la tabla.

**1. Primer viaje: guardar un gasto (POST)**

Cuando envío el formulario desde el navegador, los datos llegan a Flask mediante `request.form` y todos llegan como texto (`str`). Flask obtiene la descripción, el monto, la fecha y la categoría. La descripción es opcional: si está vacía, se guarda como `None`. El monto se valida y se convierte a `Decimal` para evitar los problemas de precisión que puede causar `float` con los valores decimales. La categoría llega como texto, pero se convierte a `int` porque en la base de datos se utiliza su ID.

Después de validar los datos, Flask llama a la función correspondiente de `db.py` y le pasa los valores ya preparados. `db.py` se conecta a PostgreSQL y ejecuta el `INSERT`. La consulta SQL contiene marcadores `%s` y los valores se envían por separado, en una tupla. Así se evita unir los datos directamente al texto de la consulta.

Cuando termina de guardar el gasto, Flask no muestra la tabla todavía. Devuelve al navegador una respuesta HTTP `302` con una cabecera `Location`, que indica a qué dirección debe ir.

**2. Segundo viaje: mostrar la tabla (GET)**

El navegador recibe la redirección y realiza automáticamente una segunda petición, esta vez con el método `GET`, a la dirección indicada en `Location`.

Flask recibe esa petición y llama a la función `listar_gastos()` de `db.py`. Esta función consulta los gastos en PostgreSQL mediante un `SELECT`. Para obtener los resultados, utiliza `RealDictCursor` de `psycopg2`, que hace que las filas recuperadas con `fetchall()` ya sean diccionarios. Por eso, `db.py` devuelve a Flask una lista de diccionarios con los gastos.

Flask recibe esa lista y la pasa a la plantilla HTML mediante `render_template()`. Jinja utiliza los datos para construir la tabla y generar la página HTML, que finalmente recibe el navegador y muestra en pantalla.

**¿Por qué se hacen dos viajes?**

Se utiliza el patrón POST-Redirect-GET. Si Flask mostrara directamente la tabla después del `INSERT`, al actualizar la página con F5 el navegador podría volver a enviar el formulario y registrar el mismo gasto otra vez. Con la redirección `302`, el navegador realiza una nueva petición `GET`, así que al actualizar la página vuelve a consultar la lista en lugar de repetir el registro.

**En resumen:** el POST guarda el gasto y termina con una redirección `302`. Después, el GET consulta los gastos y Flask pasa la lista de diccionarios a la plantilla. El navegador recibe el HTML generado, no los datos directamente desde PostgreSQL.

DIA 84
Qué archivos deben ir al repositorio

En el repositorio deben estar los archivos necesarios para que otra persona pueda entender, instalar y ejecutar el proyecto, como el código Python, las plantillas HTML, los estilos CSS, el esquema de la base de datos, `requirements.txt`, el README y `.env.example`.

No deben subirse archivos privados o que solo sirven en mi computadora, como `.env`, `venv/` o `__pycache__/`. Tampoco debo subir contraseñas ni otros datos sensibles.

La diferencia entre .env.example y .env es que el primero muestra qué variables necesita el proyecto, pero no contiene mis valores privados. Por ejemplo, indica que se necesita DB_PASSWORD, pero no debe incluir mi contraseña real. En cambio, .env contiene los valores que uso en mi computadora, como la contraseña de mi base de datos. Por eso, .env.example sí se sube al repositorio y .env no.

### Pull Request

Un Pull Request sirve para proponer cambios antes de unirlos a la rama principal. En un equipo permite que otros desarrolladores revisen el código, detecten errores y sugieran mejoras antes de aceptarlo. Si todos hicieran `push` directamente a `main`, los cambios podrían entrar sin revisión y causar problemas al resto del proyecto. Aunque hoy hice el proceso solo, pude revisar los archivos modificados en GitHub antes de unirlos.

### Diferencias entre respuestas HTML y JSON y manejo del error 404

La ruta `/gastos` actualmente devuelve una página HTML, no datos separados. Lo pude identificar por el `Content-Type: text/html` y por el contenido que aparece en la pestaña Response.

Una API devolvería los datos en formato JSON, con un `Content-Type: application/json`, para que un programa como React pueda recibirlos y mostrarlos en su propia interfaz.

También vi que cuando solicito el detalle de un gasto que no existe, el servidor devuelve un 404 en formato HTML. En una API se mantendría el código 404, pero la respuesta sería JSON con un mensaje que explique que el gasto no fue encontrado.

### Por qué una función de base de datos puede servir a HTML y JSON

La función `listar_gastos()` se encarga de consultar los gastos en PostgreSQL y devolverlos con `return`, sin preocuparse por cómo se van a mostrar.

Esto permite que diferentes rutas utilicen los mismos datos. Por ejemplo, `/gastos` recibe la lista y la muestra en una plantilla HTML, mientras que `/api/gastos` recibe esa misma lista y la convierte a JSON.

Si `listar_gastos()` usara `print()` en lugar de `return`, los datos se mostrarían en la terminal, pero las rutas no recibirían la lista para trabajar con ella.

Tampoco sería conveniente que devolviera HTML ya armado, porque la API necesita los datos para construir una respuesta JSON. Por eso es mejor que la función de base de datos se encargue únicamente de obtener y devolver los datos, y que cada ruta decida cómo presentarlos.

### Endpoints de la API

- **GET `/api/gastos`**: Devuelve la lista de gastos en JSON. También permite filtrar por mes usando el parámetro `mes`, con el formato `AAAA-MM` (por ejemplo, `?mes=2026-08`). Si el mes no es válido, devuelve un error 400 en JSON.
- **GET `/api/gastos/<int:gasto_id>`**: Devuelve los datos de un gasto específico. Si no existe, devuelve un error 404 en JSON.
- **GET `/api/categorias`**: Devuelve la lista de categorías en JSON.
- **GET `/api/reporte`**: Devuelve el reporte de gastos en JSON, con los totales por categoría, las categorías con mayor gasto y el promedio. Si todavía no hay gastos, el promedio devuelve `null` en JSON.
- **POST `/api/gastos`**: Crea un gasto y devuelve sus datos en JSON, incluyendo el ID generado. Si el Content-Type no es JSON, el cuerpo no contiene un objeto JSON o los datos no son válidos, devuelve un error 400 en JSON. Si la categoría no existe, también devuelve 400 en JSON. Si se crea correctamente, devuelve 201.
- **PUT `/api/gastos/<int:gasto_id>`**: Actualiza los datos de un gasto y devuelve sus datos actualizados en JSON. Si el gasto no existe, devuelve un error 404 en JSON. Si el Content-Type no es JSON, el cuerpo no contiene un objeto JSON o los datos no son válidos, devuelve un error 400 en JSON. Si la categoría no existe, también devuelve 400 en JSON. Si se actualiza correctamente, devuelve 200.
- **DELETE `/api/gastos/<int:gasto_id>`**: Elimina un gasto y devuelve una respuesta sin contenido (204). Si el gasto no existe, devuelve un error 404 en JSON.
- **POST `/api/categorias`**: Crea una categoría y devuelve su ID y nombre en JSON. Si el Content-Type no es JSON, el cuerpo no contiene un objeto JSON o el nombre no es válido, devuelve un error 400 en JSON. Si ya existe una categoría con ese nombre, devuelve un error 409 en JSON. Si se crea correctamente, devuelve 201.
- **DELETE `/api/categorias/<int:categoria_id>`**: Elimina una categoría y devuelve una respuesta sin contenido (204). Si la categoría no existe, devuelve un error 404 en JSON. Si tiene gastos asociados y no se puede eliminar, devuelve un error 409 en JSON.

### Códigos de respuesta HTTP

- **200:** La solicitud se realizó correctamente. Ejemplo: `GET /api/gastos` devolvió la lista de gastos.
- **201:** La petición se completó y se creó un recurso nuevo. Lo vi al registrar un gasto desde la API, que devolvió el ID 39.
- **204:** La solicitud se realizó correctamente, pero no devuelve contenido en la respuesta. Ejemplo: envié dos veces `DELETE /api/gastos/40`; la primera petición devolvió 204 porque eliminó el gasto.
- **400:** La solicitud tiene datos incorrectos o no válidos. Ejemplo: `GET /api/gastos?mes=2026-13` devolvió un error porque el mes no es válido.
- **404:** No se encontró el recurso solicitado. Ejemplo: `GET /api/gastos/923` y `GET /api/gastos/932` devolvieron un error porque esos gastos no existen.
- **409:** Los datos enviados son válidos, pero no se puede completar la operación porque entran en conflicto con el estado actual de la base de datos. Me pasó al enviar `DELETE /api/categorias/1`, porque Comida tenía gastos asociados, y al enviar `POST /api/categorias` con `{"nombre": "Comida"}`, porque ya existía una categoría con ese nombre. A diferencia del 400, el problema no está en los datos enviados, sino en lo que ya existe en la base de datos.
- **500:** Ocurre cuando el servidor tiene un error que no pudo manejar. Lo vi al enviar un array como JSON y también al enviar `"descripcion": 123`, que provocó un error al intentar usar `.strip()`.

### Werkzeug Debugger

Cuando ocurre un error 500 en modo depuración, Flask puede mostrar el Werkzeug Debugger con información del error y una consola interactiva. Desde el navegador se puede ejecutar código Python en el servidor, por eso es muy peligroso dejarlo habilitado en producción.

### 96.6 – Validación en el servidor

Aunque React valide los datos, esa validación se puede evitar. Lo comprobé quitando el atributo `required` del campo fecha con F12 y enviando el formulario vacío. Además, con Postman envié peticiones directamente a la API sin pasar por ningún formulario ni React. Por eso Flask también debe validar los datos antes de guardarlos: cualquier cliente puede enviar peticiones directamente al servidor.

### Respuesta al eliminar un gasto

Elegí responder con **204 No Content** porque confirma que el gasto se eliminó correctamente y no necesita devolver un cuerpo. Si usaba **200 OK**, podía devolver un mensaje o incluso los datos del gasto eliminado, pero eso requería preparar información adicional. Con 204 la respuesta es más simple, aunque pierdo la posibilidad de recibir esos datos en la misma respuesta. Si el gasto no existe, devuelvo 404 Not Found.

### 97.3 - Idempotencia de DELETE

Envié dos veces el mismo DELETE al gasto 40. La primera solicitud respondió 204 porque lo eliminó y la segunda respondió 404 porque ya no existía.

DELETE es idempotente porque, aunque las respuestas sean distintas, el estado final de la base de datos es el mismo: el gasto no existe. La segunda solicitud no produce un cambio adicional.

## CORS

CORS (Cross-Origin Resource Sharing) es un mecanismo que controla qué orígenes pueden acceder a las respuestas de una API desde el navegador. Un origen está formado por el protocolo, el dominio o dirección IP y el puerto. Por eso, `http://localhost:5173` y `http://localhost:8000` son orígenes distintos aunque estén en la misma computadora.

En Flask lo configuré con `flask-cors`, permitiendo únicamente `http://localhost:5173` y limitándolo a las rutas `/api/`. Al hacer las pruebas con `curl.exe`, comprobé que Flask devuelve `200 OK` y los mismos datos aunque el origen no esté permitido. La diferencia está en la cabecera `Access-Control-Allow-Origin`. Esto me permitió entender que quien bloquea el acceso a la respuesta es el navegador, no Flask. El navegador revisa si el origen está autorizado antes de permitir que JavaScript lea los datos.

Permitir cualquier origen (`*`) no es buena idea en un proyecto real porque una página maliciosa que el usuario visite podría ejecutar JavaScript en su navegador y leer las respuestas de mi API. CORS protege al usuario de ese acceso desde páginas de otros orígenes. También comprobé que `curl` puede recibir los datos sin importar el origen enviado, porque no aplica las restricciones CORS del navegador. Esto demuestra que CORS no protege al servidor ni impide que otras herramientas o clientes envíen solicitudes directamente.
