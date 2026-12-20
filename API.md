# API de registro de gastos

## Endpoints

| Método | Ruta | Qué recibe | Qué devuelve | Códigos posibles |
|---|---|---|---|---|
| GET | `/api/gastos` | Parámetro opcional `mes` con formato `AAAA-MM`, por ejemplo, `2026-12`. | Lista de gastos en JSON. Cada gasto incluye el nombre de la categoría, pero no su ID. | 200, 400 |
| GET | `/api/gastos/<gasto_id>` | ID del gasto en la ruta. | Datos de un gasto en JSON, incluyendo el nombre y el ID de su categoría. | 200, 404 |
| GET | `/api/categorias` | No recibe datos. | Lista de categorías en JSON. | 200 |
| GET | `/api/reporte` | No recibe datos. | JSON con `totales`, `categorias_mayor_gasto` y `promedio`. El promedio será `null` si no hay gastos registrados. | 200 |
| POST | `/api/gastos` | Objeto JSON con `monto`, `fecha` y `categoria` obligatorios, y `descripcion` opcional. Requiere la cabecera `Content-Type: application/json`. | Datos del gasto creado, incluido su ID. | 201, 400 |
| PUT | `/api/gastos/<gasto_id>` | ID del gasto en la ruta y objeto JSON con `monto`, `fecha` y `categoria` obligatorios, y `descripcion` opcional. Requiere la cabecera `Content-Type: application/json`. | Datos del gasto actualizado. | 200, 400, 404 |
| DELETE | `/api/gastos/<gasto_id>` | ID del gasto en la ruta. | Respuesta sin contenido. | 204, 404 |
| POST | `/api/categorias` | Objeto JSON con `nombre`. Requiere la cabecera `Content-Type: application/json`. | ID y nombre de la categoría creada. | 201, 400, 409 |
| DELETE | `/api/categorias/<categoria_id>` | ID de la categoría en la ruta. | Respuesta sin contenido. | 204, 404, 409 |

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

Los endpoints de la API también pueden devolver los códigos 404, 405 y 500 por errores generales. Si ocurre un problema de conexión con PostgreSQL, pueden devolver el código 503.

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
- Para crear o actualizar un gasto, se deben enviar los campos `monto`, `fecha` y `categoria`. El campo `descripcion` es opcional. También se requiere la cabecera `Content-Type: application/json`.
- Para crear una categoría, se debe enviar el campo `nombre` junto con la cabecera `Content-Type: application/json`.

## Ejemplos

### 1. GET `/api/gastos`

Lista los gastos registrados durante diciembre de 2026.

**Petición:**

```powershell
curl.exe -i "http://localhost:5000/api/gastos?mes=2026-12"
```

**Respuesta real:**

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:34:15 GMT
Content-Type: application/json
Content-Length: 391
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
[
  {
    "categoria": "Comida",
    "descripcion": "Chaufita",
    "fecha": "2026-12-10",
    "id": 43,
    "monto": 25.0
  },
  {
    "categoria": "Estudios",
    "descripcion": "PRUEBA FORMULARIO 96",
    "fecha": "2026-12-05",
    "id": 38,
    "monto": 123.0
  },
  {
    "categoria": "Ropa",
    "descripcion": "Jean",
    "fecha": "2026-12-01",
    "id": 37,
    "monto": 130.0
  }
]
```

### 2. GET `/api/gastos/<gasto_id>`

**Petición:**

```powershell
curl.exe -i http://localhost:5000/api/gastos/53
```

**Respuesta real:**

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Sun, 20 Dec 2026 22:10:37 GMT
Content-Type: application/json
Content-Length: 132
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "categoria": "Comida",
  "categoria_id": 1,
  "descripcion": "Chaufita",
  "fecha": "2026-12-10",
  "id": 53,
  "monto": 25.0
}
```

### 3. GET `/api/categorias`

**Petición:**

```powershell
curl.exe -i http://localhost:5000/api/categorias
```

**Respuesta real:**

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 05:34:13 GMT
Content-Type: application/json
Content-Length: 286
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
[
  {
    "id": 1,
    "nombre": "Comida"
  },
  {
    "id": 5,
    "nombre": "Entretenimiento"
  },
  {
    "id": 3,
    "nombre": "Estudios"
  },
  {
    "id": 4,
    "nombre": "Ropa"
  },
  {
    "id": 16,
    "nombre": "Salud"
  },
  {
    "id": 2,
    "nombre": "Transporte"
  }
]
```

### 4. GET `/api/reporte`

**Petición:**

```powershell
curl.exe -i http://localhost:5000/api/reporte
```

**Respuesta real:**

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 05:36:43 GMT
Content-Type: application/json
Content-Length: 524
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "categorias_mayor_gasto": [
    {
      "categoria": "Ropa",
      "total": 481.0
    }
  ],
  "promedio": 35.05,
  "totales": [
    {
      "categoria": "Ropa",
      "total": 481.0
    },
    {
      "categoria": "Estudios",
      "total": 228.0
    },
    {
      "categoria": "Comida",
      "total": 219.0
    },
    {
      "categoria": "Entretenimiento",
      "total": 50.0
    },
    {
      "categoria": "Transporte",
      "total": 38.5
    },
    {
      "categoria": "Salud",
      "total": 0.0
    }
  ]
}
```

### 5. POST `/api/gastos`

Crea un nuevo gasto.

**Cuerpo de la petición:** [datos-post-gasto.json](ejemplos_api/datos-post-gasto.json)

El archivo JSON se encuentra en la carpeta `ejemplos_api/` del proyecto. Ejecuta el comando desde la raíz del repositorio.

**Petición:**

```powershell
curl.exe -i -X POST http://localhost:5000/api/gastos `
  -H "Content-Type: application/json" `
  --data-binary "@ejemplos_api/datos-post-gasto.json"
```

**Respuesta real:**

```http
HTTP/1.1 201 CREATED
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:03:48 GMT
Content-Type: application/json
Content-Length: 152
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "categoria": "Comida",
  "categoria_id": 1,
  "descripcion": "Prueba documentaci\u00f3n API",
  "fecha": "2026-12-18",
  "id": 47,
  "monto": 1.5
}
```

### 6. PUT `/api/gastos/<gasto_id>`

Actualiza un gasto existente.
El ID `47` corresponde al gasto creado en el ejemplo 5. Si ejecutas el ejemplo en tu propia base de datos, utiliza el ID que recibiste al crear tu gasto.

**Cuerpo de la petición:** [datos-put-gasto.json](ejemplos_api/datos-put-gasto.json)

El archivo JSON se encuentra en la carpeta `ejemplos_api/` del proyecto. Ejecuta el comando desde la raíz del repositorio.

**Petición:**

```powershell
curl.exe -i -X PUT http://localhost:5000/api/gastos/47 `
  -H "Content-Type: application/json" `
  --data-binary "@ejemplos_api/datos-put-gasto.json"
```

**Respuesta real:**

```http
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:06:07 GMT
Content-Type: application/json
Content-Length: 164
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "categoria": "Comida",
  "categoria_id": 1,
  "descripcion": "Prueba documentaci\u00f3n API actualizada",
  "fecha": "2026-12-18",
  "id": 47,
  "monto": 2.5
}
```

### 7. DELETE `/api/gastos/<gasto_id>`

Elimina un gasto existente.
El ID `47` corresponde al gasto creado en el ejemplo 5. Si ejecutas el ejemplo en tu propia base de datos, utiliza el ID que recibiste al crear tu gasto.

**Petición:**

```powershell
curl.exe -i -X DELETE http://localhost:5000/api/gastos/47
```

**Respuesta real:**

```http
HTTP/1.1 204 NO CONTENT
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:06:40 GMT
Content-Type: text/html; charset=utf-8
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

### 8. POST `/api/categorias`

Crea una nueva categoría.

**Cuerpo de la petición:** [datos-post-categoria.json](ejemplos_api/datos-post-categoria.json)

El archivo JSON se encuentra en la carpeta `ejemplos_api/` del proyecto. Ejecuta el comando desde la raíz del repositorio.

**Petición:**

```powershell
curl.exe -i -X POST http://localhost:5000/api/categorias `
  -H "Content-Type: application/json" `
  --data-binary "@ejemplos_api/datos-post-categoria.json"
```

**Respuesta real:**

```http
HTTP/1.1 201 CREATED
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:25:07 GMT
Content-Type: application/json
Content-Length: 71
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "id": 30,
  "nombre": "Prueba documentaci\u00f3n API 2026-12-18"
}
```

### 9. DELETE `/api/categorias/<categoria_id>`

Elimina una categoría existente que no tenga gastos asociados.
El ID `30` corresponde a la categoría creada en el ejemplo 8. Si ejecutas el ejemplo en tu propia base de datos, utiliza el ID que recibiste al crear tu categoría.

**Petición:**

```powershell
curl.exe -i -X DELETE http://localhost:5000/api/categorias/30
```

**Respuesta real:**

```http
HTTP/1.1 204 NO CONTENT
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Fri, 18 Dec 2026 06:25:53 GMT
Content-Type: text/html; charset=utf-8
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

### 10. GET `/api/ruta-inexistente`

Prueba el error 404 al consultar una ruta de API que no existe.

**Petición:**

```powershell
curl.exe -i http://localhost:5000/api/ruta-inexistente
```

**Respuesta real:**

```http
HTTP/1.1 404 NOT FOUND
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Sun, 20 Dec 2026 22:25:26 GMT
Content-Type: application/json
Content-Length: 85
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "error": {
    "campos": {},
    "mensaje": "La ruta de la API no existe."
  }
}
```

### 11. POST `/api/categorias`
Prueba el error 400 al intentar crear una categoría sin enviar el nombre.

**Petición:**

```powershell
curl.exe -i -X POST http://localhost:5000/api/categorias `
  -H "Content-Type: application/json" `
  --data-binary "@ejemplos_api/datos-post-categoria-vacio.json"
```

**Respuesta real:**

```http
HTTP/1.1 400 BAD REQUEST
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Sun, 20 Dec 2026 22:25:48 GMT
Content-Type: application/json
Content-Length: 195
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "error": {
    "campos": {
      "nombre": [
        "El nombre de la categor\u00eda es obligatorio"
      ]
    },
    "mensaje": "Los datos de la categor\u00eda no son v\u00e1lidos."
  }
}
```

### 12. DELETE `/api/categorias/1`

Prueba el error 409 al intentar eliminar una categoría que tiene gastos asociados.

**Petición:**

```powershell
curl.exe -i -X DELETE http://localhost:5000/api/categorias/1
```

**Respuesta real:**

```http
HTTP/1.1 409 CONFLICT
Server: Werkzeug/3.1.9 Python/3.10.0
Date: Sun, 20 Dec 2026 22:26:09 GMT
Content-Type: application/json
Content-Length: 189
Access-Control-Allow-Origin: http://localhost:5173
Connection: close
```

```json
{
  "error": {
    "campos": {},
    "mensaje": "No se puede eliminar la categor\u00eda porque tiene gastos asociados. Elimina o reasigna esos gastos antes de intentarlo nuevamente."
  }
}
```
