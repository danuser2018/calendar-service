# Calendar Service - Calendario Civil

**Version:** 1.0

---

# Objetivo

El **Calendar Service** será el responsable de proporcionar información sobre el calendario civil para Nova.

En esta primera versión, el servicio gestionará exclusivamente los festivos oficiales correspondientes a un municipio determinado.

Toda la información se almacenará localmente mediante archivos JSON, permitiendo el funcionamiento completamente offline.

Los archivos de datos serán generados manualmente una vez al año.

---

# Requisitos funcionales

## RF-1. Consulta de un día

El servicio permitirá determinar si una fecha concreta es festiva.

Si la fecha corresponde a un festivo, devolverá toda la información asociada.

---

## RF-2. Consulta del próximo festivo

El servicio permitirá obtener el siguiente festivo a partir de una fecha determinada.

---

## RF-3. Consulta de todos los festivos de un año

El servicio permitirá obtener el listado completo de festivos correspondientes a un año.

---

## RF-4. Ámbito del festivo

Cada festivo indicará su ámbito.

Valores soportados:

- `national`
- `regional`
- `local`

---

## RF-5. Persistencia

Los festivos se almacenarán en archivos JSON independientes para cada año.

---

## RF-6. Información enriquecida

Las respuestas del servicio incluirán información derivada de la fecha cuando resulte útil para el consumidor.

En la versión 1 se incluirán:

- Día de la semana (`dayOfWeek`)
- Días restantes hasta el próximo festivo (`daysUntil`), cuando aplique

Estos datos serán calculados por el servicio y no se almacenarán en los archivos JSON.

---

# Requisitos no funcionales

## RNF-1. Funcionamiento offline

El servicio deberá funcionar completamente sin acceso a Internet.

---

## RNF-2. Simplicidad

Toda la información deberá almacenarse en archivos JSON fácilmente editables por un usuario.

---

## RNF-3. Sin dependencias externas

Las consultas no dependerán de APIs externas.

---

## RNF-4. Bajo consumo

Toda la información deberá cargarse en memoria durante el arranque del servicio.

---

## RNF-5. Tiempo de respuesta

Las consultas deberán resolverse en menos de **50 ms**.

---

## RNF-6. Actualización anual

Los archivos JSON serán generados manualmente una vez al año utilizando una fuente pública.

La generación del JSON queda fuera del alcance del servicio.

---

## RNF-7. Despliegue

El servicio se desplegará como un **contenedor Docker** dentro del ecosistema Nova.

---

## RNF-8. Persistencia mediante volumen Docker

Los archivos JSON no formarán parte del repositorio Git.

El contenedor montará un volumen Docker donde se almacenarán los archivos de datos.

El usuario será responsable de copiar los archivos JSON correspondientes al directorio local antes de iniciar el servicio.

---

# API REST

## Base URL

```
/api/v1
```

---

## Health Check

### Request

```
GET /api/v1/health
```

### Response

```json
{
  "status": "ok"
}
```

---

## Consultar si una fecha es festiva

### Request

```
GET /api/v1/holidays?date=2026-11-09
```

### Response (festivo)

```json
{
  "isHoliday": true,
  "holiday": {
    "date": "2026-11-09",
    "dayOfWeek": "MONDAY",
    "name": "Nuestra Señora de la Soledad",
    "scope": "local"
  }
}
```

### Response (no festivo)

```json
{
  "isHoliday": false
}
```

---

## Obtener el próximo festivo

### Request

```
GET /api/v1/holidays/next?from=2026-07-15
```

### Response

```json
{
  "date": "2026-10-12",
  "dayOfWeek": "MONDAY",
  "name": "Fiesta Nacional de España",
  "scope": "national",
  "daysUntil": 89
}
```

---

## Obtener todos los festivos de un año

### Request

```
GET /api/v1/holidays?year=2026
```

### Response

```json
{
  "year": 2026,
  "holidays": [
    {
      "date": "2026-01-01",
      "dayOfWeek": "THURSDAY",
      "name": "Año Nuevo",
      "scope": "national"
    },
    {
      "date": "2026-01-06",
      "dayOfWeek": "TUESDAY",
      "name": "Epifanía del Señor",
      "scope": "national"
    }
  ]
}
```

---

# Estructura de datos

Los archivos se almacenarán mediante un volumen Docker con la siguiente estructura:

```text
data/
└── holidays/
    ├── 2026.json
    ├── 2027.json
    └── 2028.json
```

Cada archivo contendrá exclusivamente los festivos correspondientes a ese año.

---

# Formato JSON

```json
{
  "version": 1,
  "year": 2026,
  "country": "ES",
  "region": "Madrid",
  "municipality": "Parla",
  "source": "https://calendarioslaborales.com/calendario-laboral-parla-2026.htm",
  "holidays": [
    {
      "date": "2026-01-01",
      "name": "Año Nuevo",
      "scope": "national"
    },
    {
      "date": "2026-11-09",
      "name": "Nuestra Señora de la Soledad",
      "scope": "local"
    }
  ]
}
```

---

# Instalación y despliegue

El servicio se ejecutará como un contenedor Docker.

El directorio de datos se montará mediante un volumen Docker.

Ejemplo:

```yaml
volumes:
  - ./calendar-data:/app/data
```

El usuario será responsable de colocar los archivos JSON de festivos en:

```text
calendar-data/
└── holidays/
    ├── 2026.json
    ├── 2027.json
    └── ...
```

El servicio no descargará automáticamente los datos ni incluirá archivos JSON dentro del repositorio.

---

# Entregables

La implementación deberá incluir:

## E-1. Código fuente

Implementación completa del servicio.

---

## E-2. Tests

Pruebas unitarias para la lógica de negocio.

Pruebas de integración para los endpoints REST.

---

## E-3. README

El proyecto deberá incluir un fichero `README.md` que documente, al menos:

- Objetivo del servicio.
- Arquitectura.
- Requisitos.
- Instalación.
- Configuración.
- Despliegue mediante Docker.
- Estructura del directorio de datos.
- Formato del JSON.
- Endpoints REST.
- Ejemplos de uso.

---

## E-4. GitHub Actions

El proyecto deberá incluir un workflow de GitHub Actions que:

- Se ejecute automáticamente al abrir una Pull Request.
- Instale las dependencias.
- Ejecute todas las pruebas automáticas.
- Finalice con error si alguna prueba falla.

---

# Alcance de la versión 1

Incluye:

- Consulta de una fecha.
- Consulta del próximo festivo.
- Consulta de todos los festivos de un año.
- Cálculo del día de la semana.
- Cálculo de los días restantes hasta el próximo festivo.
- Funcionamiento completamente offline.
- Persistencia mediante archivos JSON.
- Despliegue mediante Docker.
- Persistencia mediante volumen Docker.

---

# Fuera de alcance

No forman parte de esta versión:

- Cumpleaños.
- Aniversarios.
- Eventos personales.
- Rutinas.
- Google Calendar.
- CalDAV.
- Outlook.
- Recordatorios.
- Notificaciones proactivas.
- Edición de datos mediante API.
- Descarga automática de festivos.