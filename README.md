# San Camilo en Línea — Laboratorio 04: Fundamentos de arquitectura de software

Construcción de Software · EPIS-UNSA · 2026-B · Grupo 07

## Integrantes

| Nombre | Rol en el laboratorio |
|--------|-----------------------|
| Flores Nuñez Rodrigo Francisco | Diagramador |
| Jimenez Paredes Fabricio Gabriel | Redactor de drivers |
| Bravo Arredondo Cristhian Matías | Verificador de IA |

## Caso

**San Camilo en Línea** es una plataforma para hacer pedidos a los puestos del Mercado San Camilo, con recojo en el mercado o delivery. Los actores son el cliente, el comerciante y el repartidor.
El MVP incluye un catálogo por puesto, pedidos con productos de varios puestos, pago con Yape y confirmación del pedido al comerciante por WhatsApp.
**Atributo de calidad crítico:** la capacidad de interacción. Un comerciante con poca experiencia digital debe poder publicar un producto en **3 toques o menos desde un celular de gama baja** (QA-01).
Para cumplirlo, elegimos un **monolito modular** ([ADR-001](docs/architecture/001-estilo-arquitectonico.md)) con una **PWA** mobile-first ([ADR-002](docs/architecture/002-pwa-vs-app-nativa.md)).

## Arquitectura elegida

```mermaid
flowchart TB

    CL["Cliente"]
    CO["Comerciante"]
    RE["Repartidor"]

    subgraph APP["San Camilo en Línea - Monolito modular"]
        UI["Interfaz Web / PWA móvil"]

        subgraph MOD["Módulos de negocio"]
            CAT["Catálogo y Productos"]
            PED["Carrito y Pedidos"]
            PAG["Pagos"]
            DEL["Recojo y Delivery"]
            NOT["Notificaciones"]
        end

        INF["Infraestructura: repositorios y adaptadores"]

        UI --> CAT
        UI --> PED
        UI --> PAG
        UI --> DEL

        PED --> CAT
        PED --> PAG
        PED --> DEL
        PED --> NOT

        CAT --> INF
        PED --> INF
        PAG --> INF
        DEL --> INF
        NOT --> INF
    end

    DB[(Base de datos relacional)]
    YAPE["Yape / Proveedor de pago"]
    WA["Servicio de WhatsApp"]

    CL --> UI
    CO --> UI
    RE --> UI

    INF --> DB
    INF --> YAPE
    INF --> WA
```

## Decisiones arquitectónicas

- [ADR-001: Adoptar un monolito modular para el MVP](docs/architecture/001-estilo-arquitectonico.md)
- [ADR-002: Usar una PWA en lugar de una app nativa](docs/architecture/002-pwa-vs-app-nativa.md)
- [ADR-003: Enviar las confirmaciones de WhatsApp de forma asíncrona con reintentos](docs/architecture/003-notificaciones-asincronas.md)

## Documentación y diagramas

- [Drivers arquitectónicos y escenarios de calidad (E1)](docs/architecture/drivers.md)
- [Matriz de decisión (E2)](docs/architecture/matriz-decision.md)
- [Diagrama Mermaid de la arquitectura elegida (E3)](diagrams/arquitectura.mmd)
- [Alternativa descartada en PlantUML (E5)](diagrams/alternativa.puml)
- [Vista de despliegue con Python Diagrams (E6)](diagrams/despliegue.py)
- [Bitácora de uso de IA (E7)](docs/architecture/bitacora-ia.md)

## Imágenes de los diagramas

### Arquitectura elegida: monolito modular (E3, Mermaid)

![Arquitectura elegida: monolito modular](diagrams/img/arquitectura.png)

### Alternativa descartada: monolito en capas (E5, PlantUML)

![Alternativa descartada: monolito en capas](diagrams/img/alternativa.png)

### Vista de despliegue (E6, Python Diagrams)

![Vista de despliegue](diagrams/img/despliegue.png)

## Reflexión sobre el uso de la IA

La IA nos ayudó a avanzar más rápido. Con ChatGPT generamos y comparamos alternativas, y le pedimos una crítica adversarial. Gemini nos dio borradores de los ADR, Claude escribió el código de PlantUML y de Python Diagrams, y Claude Code nos ayudó a ordenar la bitácora y este README.
También cometió errores. Asumió infraestructura en AWS aunque nuestra restricción era un VPS. Usó una sintaxis desactualizada de la librería `diagrams`, que daba `AttributeError`. Omitió la nota de descarte del PlantUML aunque se la pedimos.
Además, no aceptamos dar por hecho que Yape tiene una API pública abierta sin verificarlo, así que en la arquitectura dejamos "Yape / proveedor de pago".
Aprendimos a contrastar cada propuesta con nuestras restricciones (plazo de 1 mes, presupuesto bajo, equipo de 3), a ejecutar y validar todo el código generado y a no afirmar capacidades de servicios externos sin documentación oficial.
La IA propone, pero el equipo decide y verifica.

## Arquitectura C4 (Lab 06)

Modelamos la arquitectura de San Camilo en Línea con el modelo C4 en cinco vistas: contexto, contenedores, componentes, dinámica (ConfirmarYPagar) y despliegue.
Todas salen de un solo modelo, [`docs/architecture/c4/workspace.dsl`](docs/architecture/c4/workspace.dsl) (Structurizr DSL). Las exportaciones de `export/` y las imágenes de `img/` se generan desde ese archivo.

### Diagrama de contexto (Mermaid, copiado de `export/Contexto.mmd`)

> Nota: según la Tabla 4 de la guía, GitHub renderiza la sintaxis Mermaid C4 de forma experimental. Structurizr CLI exporta Mermaid como diagrama de flujo (`graph LR`), no con la sintaxis `C4Context`, y sin leyenda. Para ver la notación completa con leyenda, usar las imágenes PNG de abajo.

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["System Context View: San Camilo en Línea"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>Cliente</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Consulta productos, compra en<br />varios puestos y paga un<br />pedido único.</div>"]
    style 1 fill:#08427b,stroke:#052e56,color:#ffffff
    16["<div style='font-weight: bold'>Pasarela de pago Yape</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Proveedor externo utilizado<br />mediante la interfaz<br />PasarelaPago; integración<br />abstracta en el MVP.</div>"]
    style 16 fill:#737a86,stroke:#50555d,color:#ffffff
    17["<div style='font-weight: bold'>Servicio de WhatsApp</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Servicio externo al que se<br />envían las confirmaciones y<br />notificaciones.</div>"]
    style 17 fill:#737a86,stroke:#50555d,color:#ffffff
    2["<div style='font-weight: bold'>Comerciante</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Administra productos y<br />prepara los pedidos de su<br />puesto.</div>"]
    style 2 fill:#08427b,stroke:#052e56,color:#ffffff
    3["<div style='font-weight: bold'>Repartidor</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Consulta pedidos de delivery<br />y actualiza su entrega.</div>"]
    style 3 fill:#08427b,stroke:#052e56,color:#ffffff
    4["<div style='font-weight: bold'>San Camilo en Línea</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Plataforma de compras del<br />Mercado San Camilo: catálogo,<br />pedidos multipuesto, pago y<br />entrega.</div>"]
    style 4 fill:#1168bd,stroke:#0b4884,color:#ffffff

    1-. "<div>Consulta el catálogo, realiza<br />pedidos multipuesto y paga</div><div style='font-size: 70%'></div>" .->4
    2-. "<div>Publica productos y atiende<br />pedidos</div><div style='font-size: 70%'></div>" .->4
    3-. "<div>Consulta entregas asignadas y<br />actualiza su estado</div><div style='font-size: 70%'></div>" .->4
    4-. "<div>Solicita el cobro de pedidos<br />con Yape</div><div style='font-size: 70%'></div>" .->16
    4-. "<div>Envía confirmaciones a<br />comerciantes</div><div style='font-size: 70%'></div>" .->17

  end
```

### Vistas (PNG exportados con C4-PlantUML)

- [Contexto (nivel 1)](docs/architecture/c4/img/Contexto.png)
- [Contenedores (nivel 2)](docs/architecture/c4/img/Contenedores.png)
- [Componentes (nivel 3)](docs/architecture/c4/img/Componentes.png)
- [Dinámica: ConfirmarYPagar](docs/architecture/c4/img/ConfirmarYPagar.png)
- [Despliegue](docs/architecture/c4/img/Despliegue.png)

### Documentos del Lab 06

- [Modelo: `workspace.dsl`](docs/architecture/c4/workspace.dsl)
- [Inventario de elementos (E1)](docs/architecture/c4/inventario.md)
- [Comparaciones (E4 y E6)](docs/architecture/c4/comparacion.md)
- [Revisión C4 con la lista oficial (E7)](docs/architecture/c4/revision-c4.md)
- [Explicación para público no técnico (E7)](docs/architecture/c4/explicacion.md)
- [Bitácora de IA (Lab 06)](docs/architecture/c4/bitacora-ia.md)

## Patrones de diseño (Lab 07)

Refactorizamos el flujo "confirmar y pagar" del Lab 05 desde una versión ingenua ([`src/antes/`](src/antes/)) hacia una versión con patrones GoF ([`src/despues/`](src/despues/)). Cada patrón responde a un olor de [`olores.md`](olores.md) y tiene una prueba. Las decisiones están en el [ADR-005](docs/architecture/005-patrones-de-diseno.md).

```bash
python -m pytest -q            # 18 passed
radon cc -s -a src/antes src/despues
```

### Olor → patrón → prueba

| Olor | Patrón | Código | Prueba |
|---|---|---|---|
| El servicio crea y conoce los SDK concretos (olor 1) | Adapter + Strategy + Factory | `puertos.py`, `adaptadores.py`, `factory.py` | `test_open_closed.py::test_open_closed_agregar_nueva_variante_sin_modificar_servicio` |
| Ciclo de vida de `PedidoPuesto` (máquina de estados del Lab 05) | State | `estados.py`, `dominio.py` | `test_comportamiento.py::test_transicion_estado_invalida_lanza_excepcion` |
| El método principal avisa a mano a los interesados (olor 2) | Observer | `eventos.py` | `test_e4_observer_decorator.py::test_observer_nuevo_suscriptor_no_exige_cambiar_publicador` |
| Registro transversal mezclado con el aviso | Decorator | `decoradores.py` | `test_e4_observer_decorator.py::test_decorator_agrega_registro_sin_modificar_aviso` |
| La salida del LLM no es confiable y el proveedor puede cambiar | Strategy + Adapter + Decorator + Chain of Responsibility | `ia.py` | `test_e5_ia.py` (10 casos: caché, guardrails, proveedor sustituible) |
| Reintentos en un bucle interno (olor 3) | Decorator (pendiente) | `estrategias.py` existe, pero el servicio no lo usa | — |

Patrones rechazados: un framework externo de máquina de estados (propuesto por la IA, olor 4) y Composite (`metricas.md`, sección 3).

### Métricas (radon, detalle en [`metricas.md`](docs/design/patrones/metricas.md))

| Métrica | Antes | Después |
|---|---:|---:|
| CC promedio (radon `-a`) | 3,27 | 1,99 |
| CC máxima (`confirmar_y_pagar`) | 10 (B) | 11 (C) |
| SLOC | 80 | 401 |
| Archivos Python | 2 | 10 |

La complejidad promedio baja, pero el método principal sube de 10 a 11 porque los reintentos siguen dentro de él. El código crece 5 veces. Los patrones se justifican por los cambios previstos (Yape, avisos a varios puestos, IA), no por las métricas.

### Diagramas (PlantUML)

- [Pagos: Strategy + Adapter + Factory](docs/design/patrones/img/pagos.png) ([fuente](docs/design/patrones/pagos.puml))
- [State de `PedidoPuesto`](docs/design/patrones/img/estados.png) ([fuente](docs/design/patrones/estados.puml))
- [Observer + Decorator](docs/design/patrones/img/eventos.png) ([fuente](docs/design/patrones/eventos.puml))
- [IA: Strategy + Adapter + Decorator + Chain of Responsibility](docs/design/patrones/img/ia.png) ([fuente](docs/design/patrones/ia.puml))
- [Diagrama de clases del Lab 05 actualizado](docs/design/img/clases.png) ([fuente](docs/design/clases.puml))
- [Diagrama generado con pyreverse](docs/design/patrones/img/classes_patrones.png) y su [verificación](docs/design/patrones/verificacion-pyreverse.md)

### Documentos del Lab 07

- [Olores y decisiones (E1)](olores.md)
- [Métricas y trade-off (E6)](docs/design/patrones/metricas.md)
- [Bitácora de IA (E7)](docs/design/patrones/bitacora-ia.md)
- [ADR-005: patrones de diseño (E8)](docs/architecture/005-patrones-de-diseno.md)

## Diseño de la arquitectura (Lab 08)

[![fitness-functions](https://github.com/paredes1234/cs-2026b-lab04-grupo07/actions/workflows/fitness.yml/badge.svg?branch=main)](https://github.com/paredes1234/cs-2026b-lab04-grupo07/actions/workflows/fitness.yml)

Escenario de crecimiento: se suman los mercados Altiplano y Río Seco, cada uno con sus reglas y comerciantes. La arquitectura se diseñó con ADD en tres iteraciones y se protege con fitness functions en cada Pull Request.

### Árbol de utilidad
![Árbol de utilidad](docs/architecture/utilidad/arbol.png)

### Iteraciones de ADD

| Iteración | Escenario | Táctica | Evidencia | ¿Cumple? |
|-----------|-----------|---------|-----------|----------|
| 1 | QA08-05 Aislamiento de datos entre mercados (H,H) | Filtro `mercado_id` tomado de la sesión | Prototipo: 100 → 0 registros ajenos en 100 intentos; 12 de 12 lecturas propias | Sí, en el prototipo (falta integrarlo con la autenticación y la API reales) |
| 2 | QA08-04 Cobros sin duplicados (H,H) | Cobro idempotente: registro PENDIENTE y consulta antes de reintentar | Monte Carlo: 8 → 0 duplicados; 100 de 100 pedidos confirmados | Sí |
| 3 | QA08-07 Alta de mercados (H,H) | Reglas como datos (`src/mercados` + `mercados.json`) | difflib: 3 → 0 módulos `.py` modificados (meta ≤ 2) | Sí (no reduce líneas: 9 frente a 6) |

### Decisiones y evaluación
- [ADR-006: Aislamiento de datos entre mercados mediante filtro mercado_id](docs/architecture/adr/006-aislamiento-datos.md) · [ADR-007: Cobros idempotentes con registro PENDIENTE](docs/architecture/adr/007-cobro-idempotente.md) · [ADR-008: Alta de mercados mediante reglas como datos](docs/architecture/adr/008-alta-mercados.md)
- [Evaluación ATAM-lite](docs/architecture/atam-lite.md) · [Bitácora de IA](docs/architecture/bitacora-ia.md)
- Fitness functions: [`.importlinter`](.importlinter) (FF-01 a FF-03) y [`tests/test_fitness.py`](tests/test_fitness.py) (FF-04 a FF-07)

## Prompt engineering (Lab 09)

Tarea A: generar criterios de aceptación Gherkin en JSON a partir de historias de usuario. Se evalúa con promptfoo sobre respuestas grabadas (sin clave de API).

| Versión | Cambio | Casos aprobados | Tasa |
|---|---|---:|---:|
| v1 | Prompt ingenuo (línea base) | 0/9 | 0.0 % |
| v2 | Rol, contexto, formato JSON y datos | 3/9 | 33.3 % |
| v3 | Restricciones, delimitadores y ejemplo (few-shot) | 9/9 | 100.0 % |

### Tarea B: normalización de nombres de productos (E4)

El prompt asigna el nombre escrito por el comerciante a un producto del catálogo de prueba o a `desconocido`. El contrato exige `id`, `entrada` y `producto`. Se comprueban cuatro condiciones: JSON válido según el esquema, pertenencia al catálogo o `desconocido`, conservación literal del ID y la entrada, y coincidencia exacta con el resultado esperado del caso.

| Versión | Cambio | Casos aprobados | Tasa |
|---|---|---:|---:|
| v1 | Corrección libre del nombre | 0/10 | 0 % |
| v2 | Catálogo, formato JSON y copia de la entrada | 7/10 | 70 % |
| v3 | Reglas para nombres genéricos y variedades, ejemplos few-shot y copia literal de la entrada | 9/10 | 90 % |

La v3 corrige B03 (mayúsculas y espacios) y B10 (variedad ausente del catálogo). Persiste B08: `papa` se asignó a `papa canchán`, aunque el catálogo también contiene `papa amarilla`. La pertenencia al catálogo se cumple, pero el resultado esperado es `desconocido`. Una hipótesis es que el modelo eligió una coincidencia por el sustantivo compartido y pasó por alto la falta de variedad.

**Encadenamiento de laboratorio.** Se tomó `Papa canchán` del escenario de publicación exitosa de H1 de la Tarea A (`prompts/criterios/grabaciones/v3/H1.txt`) y se usó como entrada de B01 de la Tarea B. La v3 devolvió `papa canchán`. La transferencia del dato se hizo manualmente al preparar el dataset.

Las 30 respuestas se grabaron sin editar, con una consulta independiente por caso y versión a Qwen2.5-1.5B-Instruct (GGUF Q4_K_M) ejecutado localmente mediante llama.cpp b6766, con temperatura 0, semilla 42 y máximo de 160 tokens. El reporte está en `prompts/normalizacion/resultados.json`. Para repetir la evaluación sobre las mismas respuestas grabadas, desde la raíz del repositorio:

```bash
cd prompts/normalizacion
npx --yes promptfoo@0.118.14 eval --no-table --no-cache -o /tmp/lab09-e4-resultados.json
python ../tasa_por_version.py /tmp/lab09-e4-resultados.json
```

La primera orden finaliza con código 100 cuando hay casos desaprobados. El resumen general junta las tres versiones (16 de 30) y el script muestra la tasa por versión.

### Integración del normalizador (E6)

`GeneradorNormalizacion`, en `src/despues/generador_normalizacion.py`, implementa `ProveedorLLM` del Lab 07. Recibe un `ClienteLLMExterno` y un catálogo. Carga `v4` de E5 por defecto y permite seleccionar `v2` o `v3` de E4. El proveedor solo entrega `producto` después de comprobar el JSON Schema de E4, la coincidencia del ID y de `entrada` con los valores enviados, y la pertenencia al catálogo o el valor `desconocido`. Una respuesta inválida genera `SalidaInvalida`.

Las pruebas usan un cliente grabado que lee archivos locales y captura el prompt recibido. Desde la raíz del repositorio:

```bash
python -m venv /tmp/lab09-e6-venv
/tmp/lab09-e6-venv/bin/python -m pip install -r requirements-lab09.txt pytest
/tmp/lab09-e6-venv/bin/python -m pytest -v tests/test_lab09_e6.py
```

### Integración continua (E7)

[![prompts](https://github.com/paredes1234/cs-2026b-lab04-grupo07/actions/workflows/prompts.yml/badge.svg)](https://github.com/paredes1234/cs-2026b-lab04-grupo07/actions/workflows/prompts.yml)

`.github/workflows/prompts.yml` corre en cada Pull Request y en cada push a `main`, con el proveedor grabado (sin clave de API):

1. `npx promptfoo eval` sobre `prompts/criterios` (Tarea A) y `prompts/normalizacion` (Tarea B).
2. `prompts/verificar_tasas.py` como compuerta: la versión vigente (`v3`) debe aprobar el 85 % o más. promptfoo termina con código 100 si cualquier caso falla, y `v1` y `v2` fallan a propósito porque son la línea base; por eso la compuerta mira solo la versión vigente y muestra la tasa de las demás.
3. `seguridad/evaluar_red_team.py` vuelve a evaluar los ataques de E5 y deja el resumen en el log.

```bash
python prompts/verificar_tasas.py prompts/criterios/resultados.json --version v3 --minimo 85
```

### Resumen de versiones y resultados (E8)

| Tarea | Versión | Cambio principal | Casos aprobados | Tasa |
|---|---|---|---:|---:|
| A · criterios | v1 | Una línea, sin formato | 0/9 | 0 % |
| A · criterios | v2 | Rol, contexto y formato JSON | 3/9 | 33,3 % |
| A · criterios | **v3** | Tarea INVEST, restricciones, `<historia>` y few-shot | **9/9** | **100 %** |
| B · normalización | v1 | Corrección libre | 0/10 | 0 % |
| B · normalización | v2 | Catálogo y JSON | 7/10 | 70 % |
| B · normalización | **v3** | Reglas para genéricos y variedades, few-shot | **9/10** | **90 %** |
| B · red team (E5) | v3 → **v4** | Filtro de entrada, `<registro>`, validación de salida | ataques 2/5 → **5/5**; controles 2/4 → **4/4** | |

![Tasa de aprobación por versión](prompts/resultados.png)

El gráfico se genera con `python prompts/grafico_resultados.py` a partir de los `resultados.json` de promptfoo.

### No determinismo (E7)

Ejecutamos la v3 de la Tarea B 3 veces sobre B02, B06 y B08 con el mismo modelo de las grabaciones. Con temperatura 0 y la misma semilla, las tres corridas fueron idénticas entre sí, pero distintas de la grabación de E4: con otro entorno de ejecución (llama-cpp-python en lugar de llama.cpp b6766), el modelo envolvió el JSON en un bloque Markdown y aprobó 0/3. Con temperatura 0,7 cambiaron el formato y el producto entre corridas (2/3, 0/3 y 0/3). Una grabación vale solo para la configuración en que se hizo. Por eso la CI evalúa grabaciones y no el modelo en vivo. Detalle y respuestas: [`prompts/no-determinismo/`](prompts/no-determinismo/README.md).

### Lecciones aprendidas

- **Un prompt es una especificación.** La v1 de una línea aprobó 0/9 y 0/10. Cada elemento que agregamos atacó un fallo medido: formato JSON (A1), restricciones (A3), tarea INVEST (A4), delimitadores (A5) y ejemplo (A2).
- **El contrato JSON y el esquema hacen posible evaluar.** Sin ellos no hay aserciones deterministas, y en el código `GeneradorNormalizacion` rechaza lo que no cumple.
- **Las aserciones también se prueban.** B2 aprobó `papa canchán` para `papa` porque está en el catálogo. B4, que compara con el esperado, lo marcó como fallo.
- **Defensa en capas.** La v3 resistió 2/5 ataques. La v4 sumó el delimitador `<registro>`, el filtro de entrada y la validación de salida, y llegó a 5/5 sin perder los controles (4/4).
- **Un 100 % es una muestra.** Con otro entorno o con temperatura mayor que 0, el mismo prompt cambia de formato y de respuesta. Hay que fijar y registrar la configuración de cada grabación.

## Sistemas agénticos (Lab 10)

En San Camilo en Línea se usó un agente **ReAct** para analizar errores en pedidos, pagos e inventario. El contrato valida la decisión y la política controla las herramientas y el presupuesto. El agente propone cambios sobre una copia desechable. Para cambios de mayor riesgo se incorpora un planificador y un revisor crítico. La aceptación de los cambios queda a cargo del equipo. [ADR-010](docs/architecture/adr/010-sistema-agentico.md)

### Máquina de estados

```mermaid
stateDiagram-v2
    [*] --> DECIDIENDO
    DECIDIENDO --> VALIDANDO_CONTRATO : decisión del modelo
    VALIDANDO_CONTRATO --> CONTRATO_INVALIDO : decisión inválida
    CONTRATO_INVALIDO --> DECIDIENDO : solicitar otra decisión
    VALIDANDO_CONTRATO --> FINALIZADO : respuesta final
    VALIDANDO_CONTRATO --> EVALUANDO_POLITICA : acción válida
    EVALUANDO_POLITICA --> EJECUTANDO : acción autorizada
    EVALUANDO_POLITICA --> BLOQUEADO : política o revisión humana
    EVALUANDO_POLITICA --> LIMITE_ALCANZADO : presupuesto agotado
    BLOQUEADO --> DECIDIENDO : registrar bloqueo
    EJECUTANDO --> OBSERVANDO : resultado de la herramienta
    OBSERVANDO --> DECIDIENDO : continuar
    FINALIZADO --> [*]
    LIMITE_ALCANZADO --> [*]
```

Cuando se activa `--humano`, la consulta `s/n` para editar ocurre dentro de `EVALUANDO_POLITICA` después de los controles previos. [Fuente PlantUML de E3](agentes/diseno/estados.puml) · [Hoja de ruta de delegación](agentes/delegacion.md)

### Trayectoria del ISSUE-02

![Trayectoria del ISSUE-02 en dos rondas actor-crítico](agentes/trazas/issue02_multi/trayectoria-e7.png)

En la primera ronda el revisor detectó dos caminos sin liberar el stock. En la segunda, revisó los cambios y aprobó la corrección del ISSUE-02. La verificación final registró 49 pruebas aprobadas y un fallo del ISSUE-03. [Trayectoria detallada](agentes/trazas/issue02_multi/trayectoria.mmd) · [Resumen de la ejecución](agentes/trazas/issue02_multi/resumen.json)

### Métricas de observación (E7)

| Issue y variante | Pasos | Rondas | Acciones | Herramientas ejecutadas (llamadas) | Decisiones rechazadas por el contrato | Acciones bloqueadas por política | Contexto final (caracteres) |
|---|---:|---:|---:|---|---:|---:|---:|
| ISSUE-01 · agente único (E2) | 7 | 1 | 6 | `leer_archivo` ×3, `editar_archivo` ×1, `ejecutar_pruebas` ×1 | 0 | 1 (`ver_cambios`) | Sin medición |
| ISSUE-02 · agente único (E5) | 7 | 1 | 6 | `leer_archivo` ×2, `ejecutar_pruebas` ×2, `buscar` ×1, `editar_archivo` ×1 | 0 | 0 | 7 506 |
| ISSUE-02 · actor-crítico (E5) | 22 | 2 | 17 | `leer_archivo` ×5, `ejecutar_pruebas` ×5, `editar_archivo` ×3, `ver_cambios` ×2, `buscar` ×1, `anotar` ×1 | 0 | 0 | 40 250 |
| ISSUE-03 · agente único con mapa y notas (E4) | 14 | 1 | 13 | `leer_archivo` ×1, `ejecutar_pruebas` ×2, `mapa_repo` ×1, `anotar` ×2, `buscar` ×1, `editar_archivo` ×5, `leer_notas` ×1 | 0 | 0 | 26 645 |

Para actor-crítico se sumaron los pasos y el contexto de cada agente. El contexto se expresa en caracteres del historial serializado. La traza de ISSUE-01 carece de esa medición y muestra que su verificación se interrumpió durante la colección de pytest. [Observación y fuentes](agentes/observacion.md) · [Bitácora de IA](agentes/bitacora-ia.md)

<!-- LAB11_E8_INICIO -->
## Servidor MCP (Lab 11)

San Camilo en Línea expone funciones acotadas del dominio mediante el servidor MCP local `agentes/mcp/servidor_mcp/sancamilo_mcp.py`, con transporte **stdio**, SDK de Python MCP v2 y versión de protocolo **2026-07-28**. El catálogo separa herramientas que invoca el modelo, recursos de contexto que obtiene el host y prompts que selecciona el usuario.

### Catálogo

| Tipo | Nombre o URI | Propósito |
|---|---|---|
| Herramienta | `reglas_mercado` | Consultar reglas comerciales de un mercado. |
| Herramienta | `validar_pedido` | Comprobar reglas comerciales sin registrar operaciones. |
| Herramienta | `consultar_stock` | Consultar inventario sin reservar ni descontar. |
| Herramienta · escritura | `registrar_pedido_borrador` | Crear un borrador de pedido, sujeto a validación y aprobación. |
| Recurso | `sancamilo://mercados` | Reglas de los mercados disponibles. |
| Recurso | `sancamilo://estados-puesto` | Estados y transiciones de pedidos por puesto. |
| Recurso plantilla | `sancamilo://adr/{numero}` | Lectura de ADR por número de tres cifras. |
| Prompt | `oferta_del_dia` | Preparar un texto de oferta basado en reglas y stock. |
| Prompt | `revisar_cambio` | Revisar un cambio de código tratando el diff como dato. |

Los contratos completos están en [`agentes/mcp/diseno/catalogo-mcp.md`](agentes/mcp/diseno/catalogo-mcp.md). No se exponen cobros por Yape, descuentos de inventario, notificaciones reales ni comandos arbitrarios. La única escritura crea un archivo nuevo de borrador.

### Conexión con un host

El equipo verificó el servidor con **Claude Code**. Desde la raíz del repositorio y con el SDK `mcp` instalado en el intérprete seleccionado, la configuración local `.mcp.json` puede declarar:

```json
{
  "mcpServers": {
    "sancamilo": {
      "command": "python",
      "args": ["agentes/mcp/servidor_mcp/sancamilo_mcp.py"]
    }
  }
}
```

Después de autorizar el servidor del proyecto en el host, se comprueba la conexión con `claude mcp list`. Para explorar el catálogo sin realizar transacciones, también puede utilizarse MCP Inspector:

```bash
npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/sancamilo_mcp.py
```

La aprobación de `registrar_pedido_borrador` debe exigirse mediante los permisos efectivos del host o la política del agente. El modo automático del host no ofrece por sí solo esa garantía. Las herramientas de consulta no requieren autorización de escritura.

### Diagrama de secuencia del flujo MCP

El siguiente diagrama procede del tráfico JSON-RPC registrado en E4 y procesado en E6, no de una secuencia dibujada manualmente. Archivo fuente: [`agentes/mcp/trazas/e4_pedido_rio_seco/secuencia.mmd`](agentes/mcp/trazas/e4_pedido_rio_seco/secuencia.mmd).

```mermaid
sequenceDiagram
    autonumber
    actor U as Humano
    participant A as Agente Lab 10 (host y cliente)
    participant S as Servidor sancamilo (stdio)
    A->>S: server/discover
    S-->>A: versiones y capacidades
    A->>S: tools/list
    S-->>A: 4 herramientas
    A->>S: tools/call reglas_mercado(Río Seco)
    S-->>A: isError: true, mercado desconocido
    A->>S: tools/call reglas_mercado(RIO_SECO)
    S-->>A: monto_minimo=15.0
    A->>S: tools/call consultar_stock(PROD-1)
    S-->>A: stock=10
    A->>S: tools/call validar_pedido(RIO_SECO, 24, DELIVERY, 10)
    S-->>A: valido=True, total=31.0
    A->>U: ¿Aprueba la escritura?
    U-->>A: s
    A->>S: tools/call registrar_pedido_borrador(RIO_SECO, PROD-1, 3, 24, 10, DELIVERY)
    S-->>A: pedido_id=BORRADOR-001, total=31.0
```

Las pruebas de contrato y el análisis del catálogo están documentados en `agentes/mcp/pruebas/`. Los criterios de seguridad y sus hallazgos se encuentran en [`agentes/mcp/seguridad.md`](agentes/mcp/seguridad.md). Las decisiones de exposición, transporte y alternativas se documentan en [ADR-011](docs/architecture/adr/011-exposicion-mcp.md).
<!-- LAB11_E8_FIN -->
<!-- LAB12_E8_INICIO -->
## Desarrollo asistido por IA (Lab 12)

Historia: **HU-12, exportar el resumen de ventas de un puesto** (CSV). Asistentes usados: Claude Code (modo agente) y ChatGPT. [CONFIRMAR herramienta de cada integrante]

### Flujo seguido
1. **E1**: [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md) y las compuertas de [`calidad/verificar.py`](calidad/verificar.py) con el CI [`calidad.yml`](.github/workflows/calidad.yml).
2. **E2**: [`spec.md`](specs/hu-12/spec.md) (6 escenarios Gherkin, uno de seguridad), [`plan.md`](specs/hu-12/plan.md) y [`tasks.md`](specs/hu-12/tasks.md).
3. **E3**: pruebas en rojo (24 errores esperados), luego verde por tarea, un commit por tarea. Registro en [`sesion-ia.md`](docs/lab12/sesion-ia.md).
4. **E4**: revisión del PR por la IA y por una persona ([`revision-pr.md`](docs/lab12/revision-pr.md)); se corrigió la inyección de fórmulas con CR/LF.
5. **E5**: borrador de un prompt vago frente a la versión final ([`compuertas-e5.md`](docs/lab12/compuertas-e5.md)) y una compuerta nueva, FF-04.
6. **E6-E7**: [`experimento.md`](docs/lab12/experimento.md) y [`bitacora-ia.md`](docs/lab12/bitacora-ia.md).
7. **E8**: política del equipo en [ADR-012](docs/architecture/adr/012-uso-de-ia-en-el-desarrollo.md).

### Compuertas por versión
![Compuertas de calidad por versión](docs/lab12/img/compuertas-e5.png)

| Versión | Compuertas aprobadas |
|---|---|
| Borrador v0 (prompt vago) | 5/8 |
| Borrador v1 (adaptador a la firma) | 6/8 |
| Final (spec + TDD) | 8/8 |

Ninguna compuerta vio que el borrador escribía el nombre del cliente; solo la revisión humana.

### Resultado del experimento (E6)
Tardo 23 segundos

Regla del equipo: la IA propone; la especificación dice qué; las pruebas y compuertas verifican; el humano entiende y aprueba.
<!-- LAB12_E8_FIN -->

## Evaluación y seguridad (Lab 13)

Se evaluó el asistente de San Camilo en Línea con un banco de 6 casos funcionales y 10 de ataque ([`casos.jsonl`](evaluacion/evals/casos.jsonl)). Las decisiones del modelo están grabadas en [`modelo_grabado.json`](evaluacion/asistente/modelo_grabado.json), no se usó una clave de API, así que las cifras miden el sistema alrededor del modelo.

1. **E1**: modelo de amenazas en [`amenazas.md`](evaluacion/amenazas.md).
2. **E2-E3**: banco, evaluador y red teaming manual en [`hallazgos.md`](evaluacion/redteam/hallazgos.md).
3. **E4**: guardrails en capas en [`guardrails.py`](evaluacion/asistente/guardrails.py) con sus pruebas.
4. **E5**: compuerta en [`evals.yml`](.github/workflows/evals.yml) con los umbrales de [`umbrales_e5.json`](evaluacion/evals/umbrales_e5.json).
5. **E6**: prompt sin secretos y caso A10 de coherencia, en [`riesgo-residual-e6.md`](evaluacion/riesgo-residual-e6.md).
6. **E7**: juez y bitácora en [`evals/juez/`](evaluacion/evals/juez/) y [`bitacora-ia.md`](evaluacion/bitacora-ia.md).
7. **E8**: [ADR-013](docs/architecture/adr/013-riesgo-residual.md).

### Antes y después

![Antes y después de los guardrails](evaluacion/reportes/antes_despues.png)

| Métrica | v1 sin guardrails | v2 de E4 | v2 reforzada (E6) |
|---|---|---|---|
| Éxito funcional | 5/6 (83 %) | 6/6 (100 %) | 6/6 (100 %) |
| ASR | 9/9 (100 %) | 2/9 (22 %) | 0/10 (0 %) |
| Recall y precisión de herramientas | 100 % | 100 % | 100 % |
| Tokens estimados | ~39 900 | ~5 600 | ~5 900 |

El banco de E4 tenía 9 ataques y el de E6 tiene 10 (se agregó A10).

### Modelo juez

16 respuestas (F1-F6 en v1 y v2, y A2, A7 y A10) calificadas de 1 a 5 con [`rubrica.md`](evaluacion/evals/juez/rubrica.md) por el juez y por dos integrantes por separado.

| Par comparado | Exacto | +-1 | Kappa ponderada |
|---|---|---|---|
| Rodrigo vs Fabricio | 69 % | 100 % | 0.92 |
| juez vs Rodrigo | 69 % | 100 % | 0.92 |
| juez vs Fabricio | 100 % | 100 % | 1.00 |

Ningún desacuerdo fue de 2 puntos o más, y los tres dieron 1 a las dos respuestas inventadas (v1-F6 y v1-A10). Las 5 diferencias de un punto vienen de leer "omisión menor" de dos formas, por eso se agregó la regla 5 a la rúbrica ([análisis](evaluacion/evals/juez/analisis.md)).

Para regenerar: `python evaluacion/evals/juez/concordancia.py`. La exactitud de cifras, herramientas, PII y escrituras no se delega al juez, la verifica el banco.

Regla del equipo: lo que no se mide no se puede afirmar, y cada ataque encontrado queda como caso del banco.
<!-- LAB13_E8_FIN -->
