# Laboratorio de Monitoreo - Sistema de Pedidos Distribuido

## Arquitectura

El sistema está compuesto por cuatro servicios Dockerizados:

- **gateway**: punto de entrada principal del sistema.
- **pedidos**: servicio encargado de consultar pedidos.
- **inventario**: servicio encargado de consultar productos disponibles.
- **pagos**: servicio encargado de procesar pagos. Este servicio simula fallos constantes.

El gateway se comunica con los servicios internos usando los nombres definidos en `docker-compose.yml`:

```txt
gateway -> pedidos:5000
gateway -> inventario:5000
gateway -> pagos:5000
```

---

## Ejecución del proyecto

```bash
docker compose up --build
```

Para detener todo:

```bash
docker compose down
```

---

## Endpoints principales

### Gateway

```txt
http://localhost:5000/
http://localhost:5000/pedidos
http://localhost:5000/inventario
http://localhost:5000/pagos
http://localhost:5000/monitoreo
http://localhost:5000/metricas
```

### Servicios directos

```txt
http://localhost:5001/health     -> pedidos
http://localhost:5002/health     -> inventario
http://localhost:5003/health     -> pagos
```

---

# FASE 1 — Logs

En esta fase se agregaron logs descriptivos en los servicios y en el gateway.

Los logs permiten observar cuándo un servicio recibe una petición, cuándo responde correctamente y cuándo se presenta un error.

Ejemplo de logs del gateway:

```txt
[GATEWAY] Consultando servicio pedidos en /pedidos
[GATEWAY] pedidos respondió con código 200 en 0.012 s
[ERROR] Servicio pagos no disponible
```

Para ver los logs:

```bash
docker compose logs laboratorio_monitoreo_explica-gateway-1
```

También se pueden revisar logs por servicio:

```bash
docker compose logs  laboratorio_monitoreo_explica-pedidos-1
docker compose logs  laboratorio_monitoreo_explica-inventario
docker compose logs  laboratorio_monitoreo_explica-pagos-1
```

![Evidencia Fase 1](evidencias/fase1.png)

---

# FASE 2 — Health Checks

Se agregó el endpoint `/health` en cada microservicio.

Ejemplo:

```json
{
  "status": "ok",
  "servicio": "pedidos"
}
```

Estos endpoints permiten validar si un servicio está vivo sin ejecutar toda la lógica del negocio.

Endpoints health:

```txt
http://localhost:5001/health
http://localhost:5002/health
http://localhost:5003/health
```

![Evidencia Fase 2](evidencias/fase2.png)

---

# FASE 3 — Monitoreo

Se creó el endpoint `/monitoreo` en el gateway.

Este endpoint consulta el `/health` de todos los servicios:

- pedidos
- inventario
- pagos

Ejemplo de respuesta cuando todo funciona:

```json
{
  "estado_general": "ok",
  "servicios": {
    "pedidos": {
      "status": "ok",
      "disponible": true,
      "codigo_http": 200,
      "tiempo_respuesta_s": 0.015
    }
  }
}
```

Si un servicio está caído, el gateway lo marca como `down` y cambia el estado general a `alerta`.

![Evidencia Fase 3](evidencias/fase3.png)

---

# FASE 4 — Simulación de fallos

Para simular la caída del servicio de pagos se utilizó:

```bash
docker compose stop pagos
```

Luego se probó:

```txt
http://localhost:5000/monitoreo
http://localhost:5000/pagos
```

Resultado esperado:

```json
{
  "status": "down",
  "disponible": false,
  "codigo_http": 503
}
```

Al revisar los logs del gateway se observa que pagos no responde, pero pedidos e inventario siguen disponibles.

Para volver a encender pagos:

```bash
docker compose start pagos
```

![Evidencia Fase 4](evidencias/fase4.png)

---

# FASE 5 — Métricas

Se creó el endpoint `/metricas` para observar:

- cantidad de peticiones por servicio
- cantidad de errores por servicio
- último tiempo de respuesta por servicio

Endpoint:

```txt
http://localhost:5000/metricas
```

Ejemplo de respuesta:

```json
{
  "metricas": {
    "pedidos": {
      "peticiones": 2,
      "errores": 0,
      "ultimo_tiempo_respuesta_s": 0.012
    },
    "pagos": {
      "peticiones": 4,
      "errores": 2,
      "ultimo_tiempo_respuesta_s": 0.018
    }
  }
}
```

Estas métricas permiten identificar qué servicio está generando más errores y cuánto tarda en responder cada uno.

![Evidencia Fase 5](evidencias/fase5.png)

---

# Resultados observados

Durante la práctica se observó que el gateway puede consultar todos los servicios y detectar cuáles están funcionando o caídos.

Cuando el servicio de pagos se apagó, el endpoint `/monitoreo` mostró el estado `down` para pagos, mientras que pedidos e inventario continuaron disponibles.

Además, el endpoint `/metricas` permitió visualizar la cantidad de errores y los tiempos de respuesta registrados por cada servicio.

---

# Conclusión

El laboratorio permitió implementar monitoreo básico en un sistema distribuido. Se agregaron logs, health checks, monitoreo centralizado desde el gateway y métricas básicas.

Con esto el sistema puede identificar servicios caídos, medir tiempos de respuesta y registrar errores, lo cual facilita el análisis del comportamiento de los microservicios.
