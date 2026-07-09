---
name: deep-research
description: Research profundo multi-fuente con verificacion adversarial y sintesis citada. Usa cuando necesites un informe riguroso, fact-checked, con fuentes reales sobre cualquier tema.
---

# Deep Research

Ejecuta investigacion profunda, multi-fuente, con verificacion cruzada y sintesis estructurada.

## Cuando usar

- Research de mercado o competidores
- Due diligence de empresa o sector
- Investigacion tecnica o regulatoria
- Cualquier pregunta que requiera mas de 3 fuentes y verificacion

## Proceso

### Fase 1: Scope (antes de buscar)
- Definir pregunta central y sub-preguntas especificas
- Identificar 3-5 angulos de busqueda distintos
- Definir que tipo de fuente es autoritativa para este tema

### Fase 2: Busqueda paralela (multi-angulo)
- Buscar por cada angulo de forma independiente
- Usar Firecrawl para contenido detallado de paginas clave
- Buscar: datos primarios, estudios, noticias recientes, opiniones de expertos
- Anotar fecha y fuente de cada dato

### Fase 3: Verificacion adversarial
- Para cada claim principal: buscar evidencia en contra
- Si hay contradiccion entre fuentes, investigar cual es mas reciente/autoritativa
- Marcar afirmaciones con nivel de confianza: [ALTO/MEDIO/BAJO]

### Fase 4: Sintesis
- Estructura: pregunta → respuesta directa → evidencia → implicaciones
- Formato: bullets con fuente entre parentesis al final
- Si hay incertidumbre, decirlo explicitamente

## Formato de salida

```
RESEARCH: [tema]
Fecha: [hoy]

RESPUESTA DIRECTA
[1-3 lineas con la respuesta principal]

HALLAZGOS CLAVE
- [hallazgo] [CONFIANZA: ALTO] (fuente, fecha)
- [hallazgo] [CONFIANZA: MEDIO] (fuente, fecha)

CONTRADICCIONES / INCERTIDUMBRE
- [donde las fuentes difieren o hay gaps]

IMPLICACIONES PARA [contexto especifico]
- [lo que esto significa para la decision o proyecto]

FUENTES PRINCIPALES
1. [URL o referencia]
2. ...
```

## Reglas

- Nunca inventar datos — si no hay fuente, decirlo
- Fecha del dato siempre que sea posible
- Si la pregunta esta mal especificada, hacer preguntas aclaratorias antes de buscar
- Guardar progreso en archivo mientras se trabaja, no al final
