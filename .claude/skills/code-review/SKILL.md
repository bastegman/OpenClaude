---
name: code-review
description: Revision de codigo del diff actual o de un PR. Detecta bugs, problemas de seguridad, oportunidades de simplificacion y mejoras de rendimiento. Usa --fix para aplicar las correcciones directamente.
---

# Code Review

Revisa el diff actual o un PR especificado y reporta hallazgos accionables.

## Niveles de esfuerzo

- **low** — revision rapida, solo bugs claros y problemas de seguridad evidentes
- **medium** — revision completa: bugs, seguridad, performance, simplificacion (default)
- **high** — revision exhaustiva: todo lo anterior + edge cases, tests, arquitectura

## Proceso

### 1. Obtener el diff
```bash
git diff HEAD  # cambios no staged
git diff main...HEAD  # cambios en branch vs main
```

### 2. Analizar por dimension

**Bugs (prioridad 1)**
- Condiciones de carrera
- Null/undefined no manejados
- Logica incorrecta
- Off-by-one errors
- Recursos no liberados

**Seguridad (prioridad 2)**
- Inyeccion (SQL, comando, XSS)
- Datos sensibles en logs o respuestas
- Autenticacion/autorizacion incorrecta
- Dependencias vulnerables
- Secrets hardcodeados

**Performance (prioridad 3)**
- N+1 queries
- Operaciones O(n²) evitables
- Renderizados innecesarios
- Datos no necesarios cargados

**Simplificacion (prioridad 4)**
- Codigo duplicado
- Abstracciones prematuras
- Complejidad innecesaria
- Variables / funciones no usadas

### 3. Verificar hallazgos
Para cada hallazgo: confirmar que es real leyendo el contexto completo, no solo el diff.

### 4. Reportar

```
CODE REVIEW — [archivo/PR]
Fecha: [hoy] | Esfuerzo: [nivel]

BUGS (N encontrados)
[archivo:linea] [descripcion] — [impacto]

SEGURIDAD (N encontrados)
[archivo:linea] [descripcion] — [severidad: CRITICA/ALTA/MEDIA]

PERFORMANCE
[archivo:linea] [descripcion]

SIMPLIFICACION
[descripcion general]

VEREDICTO: [APROBADO / CAMBIOS MENORES / CAMBIOS REQUERIDOS]
```

## Flags

- `--fix` — aplicar correcciones directamente al codigo despues del review
- `--comment` — no disponible en este setup (sin GitHub PR API)
- `ultra` — lanzar workflow multi-agente de revision exhaustiva

## Reglas

- Un hallazgo por linea, especifico y accionable
- No reportar estilo/formato salvo que sea seguridad o bug
- Si no hay problemas, decirlo explicitamente
- Priorizar por impacto real, no por cantidad de hallazgos
