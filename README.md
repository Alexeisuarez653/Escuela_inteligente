# Escuela Inteligente · Control de acceso con QR

Aplicación web académica para gestionar alumnos y registrar accesos a un plantel mediante códigos QR. Integra administración de alumnos y usuarios, una pantalla de validación, historial de accesos y consultas analíticas.

**Proyecto de portafolio backend/web:** conecta una interfaz renderizada con Flask, persistencia en MySQL y generación de códigos QR y documentos PDF. No utiliza reconocimiento facial ni inteligencia artificial.

![Pantalla de inicio de sesión de Escuela Inteligente](docs/images/login.png)

## Funcionalidades

| Área | Implementación |
| --- | --- |
| Alumnos | Alta, edición, eliminación y filtro por carrera, con fotografía asociada. |
| Identificación | Generación de QR por alumno y exportación de códigos a PDF. |
| Validación | Lectura de QR desde el navegador y registro del acceso en MySQL. |
| Seguimiento | Historial individual y pantalla de analíticas de accesos. |
| Usuarios | Cuentas con roles `ADMIN` y `VALIDADOR`, y verificación de contraseñas mediante hashes. |

El **administrador** dispone de las funciones de gestión; el **validador** utiliza la pantalla de escaneo. Los roles existen en el código, pero su protección no es uniforme en todas las rutas: ver [alcance y seguridad](#alcance-y-seguridad).

## Recorrido visual

### Iniciar sesión

El formulario identifica al usuario antes de acceder a las funciones correspondientes a su rol. La captura de portada muestra la pantalla sin introducir credenciales.

### Validar un acceso

La pantalla del escáner permite solicitar acceso a la cámara o seleccionar una imagen con un QR. Tras la lectura, la aplicación consulta al alumno y registra el acceso mediante `/api/scan`.

![Pantalla del escáner esperando un código QR, sin cámara activada](docs/images/escaner.png)

> Las imágenes son capturas reales de las rutas `/login` y `/scan` en una copia temporal de la aplicación. Para obtenerlas se bloqueó todo acceso a MySQL y las solicitudes POST. No se copiaron fotografías ni códigos QR existentes, no se activó la cámara y no se validó ningún alumno. Estas capturas muestran las interfaces, no una prueba del flujo completo de acceso.

## Tecnologías y habilidades demostradas

| Tecnología | Uso en el proyecto |
| --- | --- |
| Python · Flask | Rutas HTTP, formularios, sesiones, respuestas JSON y renderizado de plantillas. |
| MySQL · mysql-connector-python | Persistencia relacional y acceso a datos mediante módulos DAO. |
| Jinja2 · HTML · CSS · JavaScript | Formularios, tablas e interacción en el navegador. |
| qrcode · Pillow | Generación de códigos QR y manejo de imágenes. |
| ReportLab | Composición y exportación de documentos PDF. |
| html5-qrcode · Chart.js | Lectura de QR en el navegador y representación de analíticas. |
| Werkzeug | Generación y comprobación de hashes de contraseñas. |

**Arquitectura monolítica con separación de responsabilidades:** navegador → rutas Flask en `app.py` → módulos DAO en `models/` → MySQL. Las vistas se mantienen en `templates/` y sus recursos en `static/`.

## Ejecutar localmente

### Requisitos

- Python 3, `pip` y `venv`. La preparación de las capturas se realizó con Python 3.13.
- Una instancia **aislada de MySQL para desarrollo** y un usuario con permisos sobre ella.
- Navegador moderno. El escaneo con cámara necesita permiso y un contexto seguro, como `localhost` o HTTPS.
- Acceso a los CDN utilizados por Chart.js y html5-qrcode para esas pantallas.

### 1. Preparar Python

```bash
git clone https://github.com/Alexeisuarez653/Escuela_inteligente.git
cd Escuela_inteligente
python3 -m venv .venv
source .venv/bin/activate
# En Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install reportlab
```

**Dependencia pendiente:** `app.py` importa ReportLab, pero el archivo actual `requirements.txt` no lo incluye. Por eso se instala por separado en estas instrucciones; no se modificaron las dependencias para preparar este README.

### 2. Preparar una base nueva

> **Advertencia: `Schema.sql` contiene `DROP TABLE`. Elimina y recrea las tablas de alumnos, registros y usuarios. Importalo únicamente en una instancia de desarrollo nueva y desechable, nunca sobre datos que quieras conservar.**

En esa instancia aislada, reemplazá `TU_USUARIO_MYSQL` por tu usuario local:

```bash
mysql -u TU_USUARIO_MYSQL -p < Schema.sql
```

El nombre exacto del archivo es **`Schema.sql`**, con mayúscula inicial. El script crea y selecciona `escuela_inteligente`, con las tablas `alumnos`, `registros` y `usuarios`, e incluye una cuenta administrativa inicial.

Configurá la conexión local en **`config.py`**. La implementación actual usa valores en ese archivo, no variables de entorno. No publiques credenciales nuevas y provisioná una contraseña propia para la cuenta administrativa local, almacenada como hash compatible con Werkzeug; no dependas de credenciales predeterminadas.

### 3. Iniciar la aplicación

Desde la raíz del repositorio, con el entorno virtual activo:

```bash
python app.py
```

Abrí **http://127.0.0.1:5001/login**. El arranque actual habilita debug y escucha en `0.0.0.0`: usalo únicamente en un entorno de desarrollo controlado, no expuesto a Internet.

## Estructura

```text
app.py                  Rutas, sesiones, validación y generación de QR/PDF
config.py               Conexión a MySQL
Schema.sql              Estructura e inicialización de la base
models/                 Acceso a datos: alumnos, usuarios y registros
templates/              Login, administración, escáner, historial y analíticas
static/css/ · static/js/ Estilos y comportamiento del navegador
static/qrcodes/         Códigos QR generados
private_photos/         Fotografías asociadas a alumnos
docs/images/            Capturas para este README
```

## Verificación y límites

- Se instalaron las dependencias declaradas y ReportLab en un entorno virtual temporal.
- Las rutas GET `/login` y `/scan` respondieron **HTTP 200** con las conexiones a MySQL bloqueadas; se capturaron en navegador.
- No se conectó una base de datos ni se importó el esquema. Tampoco se probaron credenciales, CRUD, lectura de QR, registro de accesos, analíticas o exportaciones PDF.
- No se encontró una suite de pruebas automatizadas. La instalación completa con MySQL queda pendiente de verificación; las funcionalidades anteriores se describen a partir del código existente.

## Alcance y seguridad

Es un proyecto académico, **no una solución lista para controlar accesos reales**. Antes de un despliegue necesita revisión de autorización en todas las rutas: varias de escaneo, API, historial y PDF no tienen protecciones de sesión/rol consistentes. También requieren revisión la clave de sesión incorporada al código, las credenciales de configuración, la protección CSRF y el modo debug.

**Privacidad:** revisá `private_photos/`, `static/qrcodes/` y el historial de Git antes de compartir datos o desplegar el proyecto. Esos directorios pueden contener información identificable; que una carpeta se llame «private» no garantiza protección. Para demostraciones, usá únicamente alumnos, fotografías y QR ficticios.

Como siguientes mejoras: completar las pruebas del flujo de acceso con datos sintéticos, hacer reproducible la instalación y centralizar la configuración segura y los controles de permisos.
