# Registro de gastos

Aplicación web desarrollada con Flask y PostgreSQL para administrar gastos personales. Permite registrar, consultar, editar y eliminar gastos, administrar categorías y consultar reportes.

## Funcionalidades

- CRUD completo de gastos con validación de datos (montos positivos, fechas y categorías existentes).
- Administración de categorías.
- Reporte de gastos por categoría.
- Interfaz web con plantillas HTML (Jinja2) y CSS propio.
- API REST en JSON, además de la interfaz web.

## API REST

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/gastos` | Lista los gastos |
| GET | `/api/gastos/<id>` | Devuelve un gasto (404 si no existe) |
| POST | `/api/gastos` | Registra un gasto (201 si se crea, 400 si los datos no son válidos) |
| GET | `/api/categorias` | Lista las categorías |
| GET | `/api/reporte` | Total de gastos por categoría |

Las decisiones de diseño de la base de datos, la seguridad del formulario y la API están documentadas en [NOTAS.md](NOTAS.md).

## Tecnologías utilizadas

- Python
- Flask
- flask-cors: permite que el navegador lea las respuestas de la API desde el origen `http://localhost:5173`.
- PostgreSQL
- Psycopg2
- python-dotenv
- HTML y CSS

## Requisitos previos

Antes de empezar, instala:

- **Python 3:** necesario para ejecutar la aplicación.
- **PostgreSQL:** necesario para almacenar los datos.
- **Git:** necesario para clonar el repositorio desde GitHub.

Comprueba que Python esté disponible desde PowerShell:

```powershell
python --version
```

Si Windows no reconoce el comando `python`, prueba con:

```powershell
py --version
```

Puedes utilizar `python` cuando Windows reconoce ese comando. Si no lo reconoce, utiliza `py` para ejecutar Python antes de crear el entorno virtual.

Comprueba también PostgreSQL:

```powershell
psql --version
```

Si Windows no encuentra `psql`, utiliza la ruta completa de `psql.exe`, como se explica más adelante.

Comprueba Git con:

```powershell
git --version
```

## Instalación desde cero

### 1. Obtener el proyecto

Clona el repositorio desde GitHub:

```powershell
git clone https://github.com/carloshuayhualla79-gif/registro-gastos.git
```

Entra a la carpeta creada:

```powershell
cd registro-gastos
```

### 2. Comprobar PostgreSQL y encontrar su puerto

Comprueba los servicios instalados:

```powershell
Get-Service *postgres*
```

Para consultar la ruta de ejecución de los servicios PostgreSQL:

```powershell
Get-CimInstance Win32_Service |
    Where-Object { $_.Name -like "postgresql*" } |
    Format-List Name, PathName
```

En `PathName` puedes identificar la carpeta de instalación y la carpeta de datos indicada mediante `-D`. Si aparecen varios servicios, revisa sus rutas y puertos para identificar cuál corresponde a la instalación que quieres utilizar. Comprueba el puerto en el archivo `postgresql.conf` de esa instalación.

Para abrir `postgresql.conf`, utiliza la ruta de la carpeta de datos identificada en `PathName`. Puedes abrirlo con el Bloc de notas desde PowerShell:

```powershell
notepad "RUTA_DE_LA_CARPETA_DE_DATOS\postgresql.conf"
```

Abre ese archivo y busca la configuración:

```conf
port = 5432
```

Utiliza el puerto que aparezca en tu instalación. El puerto habitual es `5432`, pero puede ser diferente si tienes varias instalaciones de PostgreSQL.

Si `psql --version` no funciona porque Windows no encuentra el comando, utiliza la ruta completa del ejecutable. Por ejemplo, si tienes PostgreSQL 18:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" --version
```

Si tienes otra versión, cambia la ruta. También puedes utilizar la ruta completa de `createdb.exe` cuando Windows no reconozca ese comando.

### 3. Crear la base de datos

Crea una base de datos llamada `registro_gastos` con codificación UTF-8:

```powershell
createdb -h localhost -p <PUERTO> -U postgres --encoding=UTF8 --template=template0 registro_gastos
```

Reemplaza `<PUERTO>` por el puerto que encontraste en el paso anterior y `postgres` por tu usuario de PostgreSQL si utilizas otro.

Se utiliza `template0` para crear la base desde una plantilla limpia y permitir establecer la codificación UTF-8 sin heredar configuraciones adicionales de `template1`.

**Si la base de datos `registro_gastos` ya existe**, puedes elegir otro nombre para crear una base nueva. Utiliza ese mismo nombre en el comando `psql` del paso 8 y en `DB_NAME` del archivo `.env` del paso 9.

**Importante:** no ejecutes `esquema.sql` sobre una base de datos que contenga información que quieras conservar. El archivo incluye instrucciones `DROP TABLE`, que eliminan las tablas existentes y sus datos.

### 4. Crear el entorno virtual

Elige el comando según cuál reconozca Windows:

Si funciona `python`:

```powershell
python -m venv venv
```

Si Windows no reconoce `python`, pero sí `py`:

```powershell
py -m venv venv
```

El entorno virtual permite instalar las dependencias del proyecto de forma aislada.

### 5. Activar el entorno virtual

```powershell
.\venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la ejecución del script, permite la ejecución únicamente durante la sesión actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Después, vuelve a ejecutar el comando de activación.

### 6. Instalar las dependencias

Con el entorno virtual activado, utiliza el comando correspondiente:

Si funciona `python`:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si Windows no reconoce `python`, utiliza directamente el ejecutable del entorno virtual:

```powershell
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

De esta manera, las dependencias se instalan dentro del entorno virtual y no en otra instalación de Python.

### 7. Configurar la codificación antes de ejecutar el esquema

El archivo `esquema.sql` contiene textos con tildes y caracteres especiales, como "Sesión de programación" y "Pantalón".

En Windows, antes de ejecutar el archivo con `psql`, configura la codificación del cliente:

```powershell
$env:PGCLIENTENCODING = "UTF8"
```

Esto permite que `psql` interprete correctamente los caracteres del archivo y evita que se guarden textos con caracteres incorrectos.

### 8. Ejecutar el esquema SQL

Antes de ejecutar el archivo, asegúrate de que estás utilizando la base de datos correcta y que no contiene información que quieras conservar.

El archivo `esquema.sql` incluye instrucciones `DROP TABLE`, que eliminan las tablas existentes y sus datos.

Ejecuta este archivo solamente durante la instalación inicial. No lo vuelvas a ejecutar para solucionar errores.

```powershell
psql -h localhost -p <PUERTO> -U postgres -d registro_gastos -f .\esquema.sql
```

Reemplaza `<PUERTO>` por el puerto de tu instalación. Si elegiste otro nombre para la base de datos en el paso 3, utiliza ese mismo nombre después de `-d`.

### 9. Configurar el archivo `.env`

Crea el archivo `.env` copiando el ejemplo:

```powershell
Copy-Item .env.example .env
```

Abre el archivo:

```powershell
notepad .env
```

Completa las variables con los datos de tu instalación:

- `DB_HOST`: dirección del servidor PostgreSQL. Normalmente `localhost`.
- `DB_PORT`: puerto encontrado en el paso 2.
- `DB_NAME`: nombre de la base de datos creada: `registro_gastos`.
- `DB_USER`: usuario de PostgreSQL.
- `DB_PASSWORD`: contraseña de ese usuario.

Conserva los nombres de las variables de `.env.example`. No compartas el archivo `.env` ni lo subas al repositorio.

### 10. Comprobar la conexión

Con el entorno virtual activado, ejecuta:

Si funciona `python`:

```powershell
python db.py
```

Si Windows no reconoce `python`:

```powershell
.\venv\Scripts\python.exe db.py
```

El archivo `db.py` ejecuta unas consultas de prueba para comprobar que la aplicación puede conectarse a PostgreSQL.

### 11. Ejecutar la aplicación

Con el entorno virtual activado, inicia Flask:

Si funciona `python`:

```powershell
python -m flask --app app run
```

Si Windows no reconoce `python`:

```powershell
.\venv\Scripts\python.exe -m flask --app app run
```

Cuando aparezca que el servidor está ejecutándose, abre el navegador en:

http://127.0.0.1:5000

Para detener el servidor, presiona `Ctrl + C` en PowerShell.

## API

La aplicación ofrece una API REST para consultar, crear, actualizar y eliminar gastos, administrar categorías y obtener reportes en formato JSON.

Puedes consultar los endpoints, parámetros, códigos HTTP y ejemplos de respuestas en la [documentación de la API](API.md).

También puedes importar la [colección de Postman](registro-gastos.postman_collection.json) para probar las solicitudes.
