# AI Engineering - Preentrega 1

## Cliente de LLM robusto y asíncrono

Proyecto desarrollado por Paúl Matías Corrales para el curso de
AI Engineering de Coderhouse.

## Objetivo

Implementar un cliente asíncrono de modelos de lenguaje (LLM)
que permita utilizar diferentes proveedores de inteligencia
artificial mediante una arquitectura común, modular y resiliente.

## Funcionalidades

- Integración con OpenAI y Anthropic.
- Clase base abstracta BaseLLMClient.
- Selección de proveedor mediante AsyncLLMManager.
- Generación de respuestas completas.
- Streaming asíncrono de texto.
- Validación de parámetros mediante Pydantic.
- Manejo de errores de conexión y Rate Limiting.
- Reintentos con exponential backoff.
- Timeouts y cierre de conexiones.
- Prevención de duplicación de contenido durante el streaming.
- Configuración mediante variables de entorno.

## Tecnologías

- Python 3.12.10
- Asyncio
- OpenAI SDK
- Anthropic SDK
- Pydantic
- Python-dotenv
- Pytest
- Pytest-asyncio
- HTTPX

## Estructura del proyecto

    preentrega-1/
    ├── clients/
    │   ├── __init__.py
    │   ├── base.py
    │   ├── openai_client.py
    │   └── anthropic_client.py
    ├── schemas/
    │   ├── __init__.py
    │   └── llm_request.py
    ├── services/
    │   ├── __init__.py
    │   ├── llm_manager.py
    │   └── resilience.py
    ├── tests/
    │   ├── __init__.py
    │   ├── test_clients.py
    │   ├── test_manager.py
    │   ├── test_resilience.py
    │   ├── test_schemas.py
    │   └── test_streaming.py
    ├── config.py
    ├── main.py
    ├── pytest.ini
    ├── requirements.txt
    ├── .env.example
    ├── .gitignore
    └── README.md

## Instalación

Requiere Python 3.12 o superior.

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Configuración

Crear un archivo .env utilizando .env.example como referencia.

Completar las API keys de los proveedores que se desean utilizar.

La variable LLM_PROVIDER permite seleccionar openai o anthropic
sin modificar el código fuente.

Los modelos utilizados para las pruebas son:

- OpenAI: gpt-4o-mini
- Anthropic: claude-haiku-4-5-20251001

## Ejecución

```bash
python main.py
```

La aplicación ofrece tres opciones:

1. Generar respuesta completa.
2. Generar respuesta con streaming.
3. Salir.

## Validación de parámetros

Pydantic valida los siguientes campos:

| Parámetro   | Validación     | Valor por defecto |
| ----------- | -------------- | ----------------- |
| prompt      | Texto no vacío | Obligatorio       |
| temperature | Entre 0 y 1    | 0.7               |
| max_tokens  | Entre 1 y 4096 | 1024              |

Por compatibilidad con el SDK instalado de Anthropic,
el parámetro temperature no se envía a dicho proveedor.

## Resiliencia

El sistema implementa:

- Hasta tres intentos por operación recuperable.
- Exponential backoff de 1 y 2 segundos.
- Timeout de 30 segundos por intento de generación completa.
- Timeout de red para streaming.
- Manejo de errores HTTP 408, 429 y 5xx.
- Manejo de errores de conexión.
- Prevención de reintentos después de entregar texto en streaming.

## Pruebas automatizadas

Ejecutar:

```bash
python -m pytest -v
```

Último resultado registrado:

    40 passed in 6.46s

Las pruebas automatizadas utilizan respuestas simuladas,
por lo que no requieren API keys ni consumen créditos.

## Seguridad

Las API keys se almacenan en variables de entorno.

El archivo .env y el entorno virtual .venv están excluidos
del control de versiones mediante .gitignore.

Nunca deben publicarse credenciales privadas.

## Criterios de evaluación

| Criterio                        | Ponderación |
| ------------------------------- | ----------- |
| Abstracción de proveedores      | 35%         |
| Streaming asíncrono             | 25%         |
| Validación con Pydantic         | 20%         |
| Resiliencia y manejo de errores | 20%         |

## Autor

Paúl Matías Corrales

Desarrollador Full Stack | Estudiante de AI Engineering

Coderhouse - Preentrega 1
