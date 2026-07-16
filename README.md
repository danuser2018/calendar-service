# Calendar Service

## Descripción

**Calendar Service** es el microservicio responsable de proporcionar información sobre el calendario civil (festivos oficiales) al asistente de voz Nova.

Su propósito fundamental es gestionar localmente la persistencia y consulta offline de festivos oficiales municipales mediante ficheros JSON estructurados por año. Al arrancar, el servicio carga toda la información en memoria para resolver peticiones de forma instantánea (en menos de 50 ms).

---

## Objetivos

* Proveer una consulta offline y rápida de festivos municipales, regionales y nacionales.
* Exponer una API REST consistente y estable que cumpla estrictamente con la directiva **ADR-004** del ecosistema.
* Cargar los datos en memoria durante el inicio del servicio para optimizar la latencia (< 50 ms).
* Permitir la persistencia y actualización de festivos mediante montaje de volúmenes Docker (sin incluir los datos JSON en el repositorio de Git).

---

## Estado del proyecto

Versión actual: **1.0.0 (MVP)**

Características implementadas:

* API REST asíncrona desarrollada en FastAPI.
* Base de datos en memoria para almacenamiento y ordenación de festivos cargados dinámicamente desde archivos JSON.
* Formato estandarizado de errores HTTP 400 y 404 conforme a la directiva **ADR-004** y **ADR-016**.
* Configuración completa a través de variables de entorno mediante `pydantic-settings`.
* Contenerización y configuración de Docker con comprobaciones de salud (healthcheck).
* Suite de pruebas unitarias y de integración con pytest.

---

## Responsabilidades

Calendar Service **debe**:
* buscar y cargar dinámicamente archivos JSON en el directorio `DATA_DIR/holidays/` al iniciar;
* resolver consultas de festivos para fechas o años concretos en menos de 50 ms;
* calcular de forma dinámica el día de la semana (`dayOfWeek`) y días restantes (`daysUntil`);
* responder con los códigos de estado HTTP correctos (200, 400, 404) y el formato estándar en caso de error.

Calendar Service **no debe**:
* descargar datos de festivos automáticamente de internet;
* persistir datos en una base de datos externa o relacional;
* permitir modificaciones de festivos mediante peticiones HTTP (API de solo lectura).

---

## Arquitectura

```
                 +----------------------+
                 |      Orquestador     |
                 +----------+-----------+
                            |
                            |
                 REST API (GET /api/v1/holidays)
                            |
                            v
                 +----------------------+
                 |   Calendar Service   |
                 +----------+-----------+
                            |
                  Base de Datos en Memoria
                            |
                            v
                 +----------------------+
                 |  Volumen de Datos    |
                 | (holidays/*.json)    |
                 +----------------------+
```

---

## Variables de entorno

El servicio se configura mediante las siguientes variables de entorno:

| Variable | Descripción | Valor por defecto |
| :--- | :--- | :--- |
| `LOG_LEVEL` | Nivel de logs del servidor (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |
| `DATA_DIR` | Directorio local donde se almacenan los archivos JSON de festivos | `/app/data` |
| `PORT` | Puerto donde escuchará el servidor Uvicorn | `8000` |
| `HOST` | Dirección de enlace host del servidor | `0.0.0.0` |

Ejemplo de archivo `.env`:

```env
LOG_LEVEL=INFO
DATA_DIR=/app/data
PORT=8000
HOST=0.0.0.0
```

---

## Estructura de Datos (JSON)

Los archivos de festivos deben guardarse en la ruta `DATA_DIR/holidays/` (ej. `/app/data/holidays/2026.json`) con la siguiente estructura:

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

## API REST

La base URL del servicio es `/api/v1`.

### 1. Comprobación de salud

```
GET /api/v1/health
```

#### Respuesta Correcta (HTTP 200)

```json
{
  "status": "ok"
}
```

---

### 2. Consultar festivos (fecha o año)

```
GET /api/v1/holidays
```

#### Parámetros de Consulta:
* `date`: string (formato `YYYY-MM-DD`, opcional)
* `year`: entero (opcional)

*Nota: Debe proporcionarse uno y solo uno de estos parámetros.*

#### Respuesta Correcta - Consulta por fecha (Es festivo - HTTP 200)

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

#### Respuesta Correcta - Consulta por fecha (No es festivo - HTTP 200)

```json
{
  "isHoliday": false
}
```

#### Respuesta Correcta - Consulta por año (HTTP 200)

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
      "date": "2026-11-09",
      "dayOfWeek": "MONDAY",
      "name": "Nuestra Señora de la Soledad",
      "scope": "local"
    }
  ]
}
```

#### Error: Formato de fecha inválido (HTTP 400)

```json
{
  "error": "INVALID_DATE_FORMAT",
  "message": "Date format must be YYYY-MM-DD",
  "status": 400
}
```

#### Error: Parámetros inválidos (HTTP 400)

```json
{
  "error": "INVALID_PARAMETERS",
  "message": "Either 'date' or 'year' parameter must be provided",
  "status": 400
}
```

#### Error: Año no cargado (HTTP 404)

```json
{
  "error": "DATA_NOT_FOUND",
  "message": "No holiday data found for year 2025",
  "status": 404
}
```

---

### 3. Consultar próximo festivo

```
GET /api/v1/holidays/next
```

#### Parámetros de Consulta:
* `from`: string (formato `YYYY-MM-DD`, obligatorio)

#### Respuesta Correcta (HTTP 200)

```json
{
  "date": "2026-10-12",
  "dayOfWeek": "MONDAY",
  "name": "Fiesta Nacional de España",
  "scope": "national",
  "daysUntil": 89
}
```

#### Error: Formato de fecha inválido (HTTP 400)

```json
{
  "error": "INVALID_DATE_FORMAT",
  "message": "Date format must be YYYY-MM-DD",
  "status": 400
}
```

#### Error: Sin festivos futuros (HTTP 404)

```json
{
  "error": "NO_NEXT_HOLIDAY_FOUND",
  "message": "No next holiday found from date 2026-12-26",
  "status": 404
}
```

---

## Estructura del proyecto

```
calendar-service/
│
├── app/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   └── models.py
│
├── doc/
│   └── features/
│       └── first_implementation.md
│
├── tests/
│   ├── test_api.py
│   ├── test_config.py
│   └── test_database.py
│
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
├── CHANGELOG.md
└── README.md
```

---

## Ejecución local

### 1. Crear entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar entorno y datos de prueba

Copia el archivo de variables:
```bash
cp .env.example .env
```

Crea el directorio de festivos y añade un JSON de prueba:
```bash
mkdir -p data/holidays
# Copia un JSON con festivos estructurados en data/holidays/2026.json
```

### 4. Ejecutar el servidor de desarrollo

```bash
python3 -m app.main
```

El servicio estará disponible en `http://localhost:8000`. Puedes consultar la especificación interactiva en `http://localhost:8000/docs`.

---

## Testing

Para ejecutar toda la suite de pruebas unitarias y de integración de manera local:

```bash
pytest
```

---

## Licencia

Licencia MIT.
