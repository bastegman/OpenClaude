---
name: security-review
description: Auditoria de seguridad completa del codigo pendiente en el branch actual. Detecta vulnerabilidades OWASP Top 10, secrets expuestos, problemas de autenticacion y otros riesgos. Usa antes de deploys o cuando hay cambios en auth/API.
---

# Security Review

Auditoria de seguridad del diff actual. Foco en riesgos reales, no en teoria.

## Dimensiones de revision

### Injection
- SQL injection (queries con concatenacion de strings)
- Command injection (subprocess con input de usuario)
- XSS (output de usuario sin sanitizar en HTML)
- SSTI (templates con variables de usuario)

### Autenticacion y autorizacion
- Endpoints sin autenticacion requerida
- Verificacion de permisos insuficiente
- Tokens/sessions mal gestionados
- JWT sin verificacion de firma

### Datos sensibles
- Secrets, API keys, passwords en codigo
- Datos personales en logs
- Errores que exponen informacion interna
- Respuestas API con datos innecesarios

### Dependencias
- Paquetes con vulnerabilidades conocidas (npm audit, pip check)
- Dependencias desactualizadas con CVEs

### Configuracion
- CORS demasiado permisivo
- Headers de seguridad ausentes
- TLS/SSL configuracion debil
- Variables de entorno expuestas

### Logica de negocio
- Race conditions en operaciones criticas
- IDOR (acceso a recursos de otros usuarios)
- Limites de rate no aplicados
- Validacion insuficiente de input

## Proceso

1. `git diff main...HEAD` para ver todos los cambios
2. Revisar cada dimension para los archivos cambiados
3. Para cada hallazgo: verificar que es explotable, no solo teorico
4. Clasificar por severidad: CRITICA / ALTA / MEDIA / BAJA / INFO

## Formato de salida

```
SECURITY REVIEW — [branch/fecha]

CRITICA (requiere fix antes de deploy)
[CWE-XXX] [archivo:linea] — [descripcion] — [como explotar]

ALTA
[descripcion] — [impacto]

MEDIA / BAJA
[descripcion]

RESUMEN
- N issues criticos, N altos, N medios
- VEREDICTO: [BLOQUEAR DEPLOY / DEPLOY CON FIXES / OK]
```

## Reglas

- Solo reportar vulnerabilidades explotables en el contexto de esta app
- No reportar issues teoricos sin vector de ataque real
- Prioridad 1: criticos que bloquean deploy
- Si no hay issues: decirlo explicitamente con "LIMPIO"
