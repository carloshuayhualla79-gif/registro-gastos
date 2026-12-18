# API de registro de gastos

## Endpoints

| Método | Ruta | Qué recibe | Qué devuelve | Códigos posibles |
|---|---|---|---|---|
| GET | `/api/gastos` | Parámetro opcional `mes` con formato `AAAA-MM`, por ejemplo, `2026-12`. | Lista de gastos en JSON. | 200, 400 |
| GET | `/api/gastos/<gasto_id>` | ID del gasto en la ruta. | Datos del gasto en JSON. | 200, 404 |
| GET | `/api/categorias` | No recibe datos. | Lista de categorías en JSON. | 200 |
| GET | `/api/reporte` | No recibe datos. | JSON con `totales`, `categorias_mayor_gasto` y `promedio`. El promedio será `null` si no hay gastos registrados. | 200 |
| POST | `/api/gastos` | Objeto JSON con `descripcion`, `monto`, `fecha` y `categoria`. Requiere la cabecera `Content-Type: application/json`. | Datos del gasto creado, incluido su ID. | 201, 400 |
| PUT | `/api/gastos/<gasto_id>` | ID del gasto en la ruta y objeto JSON con `descripcion`, `monto`, `fecha` y `categoria`. Requiere la cabecera `Content-Type: application/json`. | Datos del gasto actualizado. | 200, 400, 404 |
| DELETE | `/api/gastos/<gasto_id>` | ID del gasto en la ruta. | Respuesta sin contenido. | 204, 404 |
| POST | `/api/categorias` | Objeto JSON con `nombre`. Requiere la cabecera `Content-Type: application/json`. | ID y nombre de la categoría creada. | 201, 400, 409 |
| DELETE | `/api/categorias/<categoria_id>` | ID de la categoría en la ruta. | Respuesta sin contenido. | 204, 404, 409 |

Cualquier endpoint puede devolver 503 si no se puede establecer conexión con PostgreSQL.

## Códigos de respuesta

- **200:** La solicitud se realizó correctamente.
- **201:** La solicitud se completó y se creó un recurso nuevo.
- **204:** La solicitud se realizó correctamente, pero no devuelve contenido.
- **400:** La solicitud tiene datos incorrectos, no contiene un objeto JSON válido o no incluye la cabecera `Content-Type: application/json` cuando es necesaria.
- **404:** El recurso solicitado no existe o la ruta no se encuentra.
- **405:** El método HTTP utilizado no está permitido para esa ruta.
- **409:** La operación entra en conflicto con los datos existentes, por ejemplo, al intentar crear una categoría duplicada o eliminar una categoría que tiene gastos asociados.
- **500:** Ocurrió un error interno al procesar la solicitud.
- **503:** No se pudo establecer conexión con PostgreSQL.

Cualquier endpoint puede devolver los códigos **405** y **500**.

## Formato de errores

Las respuestas de error utilizan esta estructura:

```json
{
  "error": {
    "mensaje": "Descripción del error",
    "campos": {}
  }
}
```

En las tres validaciones de datos (crear gasto, actualizar gasto y crear categoría), `campos` contiene los errores agrupados por nombre de campo. En las demás respuestas de error, `campos` siempre es un objeto vacío.

## Parámetros y datos

- Para filtrar gastos por mes, se utiliza el parámetro opcional `mes` con formato `AAAA-MM`, por ejemplo, `2026-12`.
- Para crear o actualizar un gasto, se deben enviar los campos `descripcion`, `monto`, `fecha` y `categoria`, junto con la cabecera `Content-Type: application/json`.
- Para crear una categoría, se debe enviar el campo `nombre` junto con la cabecera `Content-Type: application/json`.
