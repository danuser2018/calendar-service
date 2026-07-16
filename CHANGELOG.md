# Registro de cambios

Todos los cambios notables de este proyecto se documentan en este fichero.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).

## Guía de uso

Cada versión se documenta bajo su número de versión y fecha de publicación.
Los cambios se agrupan en las siguientes categorías:

- **Añadido** — nuevas funcionalidades.
- **Cambiado** — cambios en funcionalidades existentes.
- **Obsoleto** — funcionalidades que serán eliminadas en versiones futuras.
- **Eliminado** — funcionalidades eliminadas en esta versión.
- **Corregido** — corrección de errores.
- **Seguridad** — correcciones de vulnerabilidades.

---

## [1.0.0] - 2026-07-16

### Añadido

- Fichero `CONTRIBUTING.md` con el flujo de trabajo Trunk Based Development,
  convenciones de commits, guía de Pull Requests y buenas prácticas para
  desarrollo asistido con IA.
- Fichero `CHANGELOG.md` con el formato Keep a Changelog v1.1.0 en castellano.
- Configuración del agente de IA mediante el directorio `.agent` y el enlace simbólico a las skills compartidas del ecosistema.
- Implementación inicial del microservicio de calendario civil en FastAPI y Pydantic.
- Base de datos en memoria para carga y consulta rápida offline de festivos desde archivos JSON anuales.
- Endpoints de salud (`/api/v1/health`), consulta de festivo/año (`/api/v1/holidays`) y próximo festivo (`/api/v1/holidays/next`).
- Formato estandarizado de excepciones y respuestas de error según la directiva ADR-004.
- Archivo Dockerfile de contenedorización y workflow de prueba automatizado (.github/workflows/test.yml).

### Corregido

- Agregado `tests/__init__.py` para solucionar el error de importación `ModuleNotFoundError: No module named 'app'` en los entornos de integración continua (CI) y local.
- Creado `pytest.ini` para silenciar advertencias de depreciación (`httpx`) y configurar `asyncio_mode = auto`.

---

<!-- Plantilla para nuevas versiones:

## [X.Y.Z] - AAAA-MM-DD

### Añadido
-

### Cambiado
-

### Obsoleto
-

### Eliminado
-

### Corregido
-

### Seguridad
-

-->

[Sin publicar]: https://github.com/danuser2018/calendar-service/compare/HEAD...HEAD
