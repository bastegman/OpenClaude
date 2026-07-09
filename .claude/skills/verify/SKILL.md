---
name: verify
description: Verifica que un cambio de codigo funciona correctamente ejecutando la app y observando comportamiento real. Usa despues de implementar algo para confirmar que funciona antes de reportarlo como hecho.
---

# Verify

Verifica que una implementacion realmente funciona observando comportamiento en ejecucion.

## Proceso

### 1. Entender que verificar
- Leer el cambio reciente (git diff HEAD~1)
- Identificar: que deberia funcionar ahora que no funcionaba antes?
- Definir casos de prueba: golden path + 1-2 edge cases

### 2. Ejecutar el sistema
- Buscar como correr el proyecto (package.json, Makefile, README, scripts/)
- Arrancar en modo desarrollo / test
- Observar output y errores

### 3. Ejercitar el cambio
- Ejecutar el golden path directamente
- Comprobar que el resultado es el esperado
- Intentar al menos un edge case relevante

### 4. Monitorear
- Revisar logs de consola / servidor
- Verificar que no hay errores no manejados
- Comprobar que otras features no se rompieron (regression check)

### 5. Reportar
```
VERIFICACION — [feature/cambio]
Estado: [OK / FALLO / PARCIAL]

Golden path: [resultado]
Edge cases probados: [resultado]
Regresiones: [ninguna / listado]

Conclusion: [listo para ship / necesita cambios]
```

## Reglas

- Si no se puede correr la app, decirlo explicitamente en vez de asumir que funciona
- No reportar "verificado" si solo se ejecutaron tests unitarios sin tocar el feature real
- Si hay fallo, describir exactamente que fallo y el error completo
