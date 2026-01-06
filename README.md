
=======
# Sistema de Validación de Accesos con QR – Escuela Inteligente

Este proyecto es un sistema web para la gestión y validación de accesos de alumnos mediante códigos QR.  
Fue desarrollado como una solución académica para mejorar el control de entradas en un plantel educativo, facilitando el registro, la supervisión y la consulta de accesos de forma sencilla y ordenada.

El sistema maneja dos roles principales:
- **Administrador**, encargado de la gestión general del sistema.
- **Validador**, responsable de escanear los códigos QR para registrar accesos.

---

## Tecnologías utilizadas

- Python 3  
- Flask  
- MySQL  
- HTML, CSS y JavaScript  

---

## Arquitectura del sistema

El sistema utiliza una arquitectura **monolítica** basada en el patrón **MVC (Modelo–Vista–Controlador)**:

- **Modelo**: manejo de la base de datos y la lógica de acceso a la información.
- **Vista**: interfaces web desarrolladas con HTML y CSS.
- **Controlador**: rutas y lógica principal de la aplicación en Flask.

Esta arquitectura permitió un desarrollo más organizado y fácil de mantener.

---

## Requisitos del sistema

- Python 3 instalado  
- MySQL Server en ejecución  
- Navegador web moderno  

---

## Instalación

1. Clonar el repositorio del proyecto.
2. Crear un entorno virtual de Python.
3. Instalar las dependencias del proyecto desde el archivo `requirements.txt`.
4. Importar el archivo `schema.sql` en MySQL para crear la base de datos y las tablas.
5. Configurar las credenciales de conexión a la base de datos en el archivo de configuración.
6. Ejecutar la aplicación con Flask.

---

## Base de datos

La base de datos se llama **`escuela_inteligente`** y contiene las siguientes tablas:

- **alumnos**: información general de los alumnos y su código QR.
- **registros**: historial de accesos registrados mediante el escaneo de QR.
- **usuarios**: cuentas del sistema con sus respectivos roles.

El archivo `schema.sql` incluye la estructura completa y un usuario administrador inicial.

---

## Usuario administrador inicial

El sistema cuenta con un usuario administrador creado automáticamente al importar la base de datos:

- Usuario: `admin`
- Rol: `ADMIN`

---

## Funcionalidades principales

- Registro, edición y eliminación de alumnos.
- Generación automática de códigos QR para cada alumno.
- Escaneo de códigos QR para registrar accesos.
- Visualización del historial de accesos.
- Gestión de usuarios validadores.
- Control de acceso basado en roles.

---

## Alcance del proyecto

El sistema está enfocado en un entorno escolar y fue diseñado para cubrir las necesidades básicas de control de accesos, manteniendo una interfaz clara y un flujo de trabajo intuitivo para los usuarios del sistema.

