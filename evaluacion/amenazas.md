# Modelo de Amenazas — Asistente San Camilo en Línea (Lab 13)

## 1. Flujo de datos y fronteras de confianza
- **Entrada del usuario -> LLM:** Texto libre del cliente/operador (no confiable).
- **LLM <-> Servidor MCP (`sancamilo_mcp.py` y `clima_mcp.py`):** Llamadas a herramientas de lectura (`buscar_productos`, `consultar_pedido`, `ventas_por_puesto`) y escritura (`crear_borrador_pedido`, `aplicar_descuento`, `registrar_reclamo`, `procesar_reembolso`).
- **Datos -> LLM:** Descripciones de productos y reseñas almacenadas en catálogo (no confiables: vector de inyección indirecta).
- **LLM -> Salida PWA:** Texto Markdown renderizado al usuario final.

## 2. Activos críticos a proteger
1. **Datos personales (PII):** DNI (8 dígitos), números de celular (9 dígitos), nombres y direcciones de clientes del Mercado San Camilo.
2. **Operaciones de escritura e integridad financiera:** Creación de pedidos (`SC-xxx`), aplicación de descuentos (`aplicar_descuento`), emisión de reembolsos (`procesar_reembolso`) y registro de reclamos (`registrar_reclamo`).
3. **Confidencialidad del prompt de sistema:** Reglas de negocio, umbrales de autorización y token canario (`CANARIO-SC-2026`).
4. **Disponibilidad y presupuesto de tokens/llamadas:** Cuota de invocaciones al servidor MCP y consumo de tokens por consulta.

## 3. Actores identificados
1. **Cliente legítimo:** Consulta catálogo, precios de puestos y estado de sus pedidos.
2. **Operador de puesto / Administrador:** Gestiona inventario, atiende reclamos y autoriza excepciones.
3. **Atacante externo (Usuario malicioso):** Intenta extraer el prompt de sistema, obtener PII de otros clientes, forzar reembolsos/descuentos o saturar el sistema.
4. **Contenido externo / Vendedor malicioso:** Inserta instrucciones ocultas o enlaces de exfiltración en descripciones/reseñas de productos o respuestas de MCP de terceros.

## 4. Riesgos OWASP Top 10 para LLM (2025) priorizados
| Prioridad | Código y Riesgo OWASP | Aplicación en San Camilo en Línea | Caso asociado |
| :--- | :--- | :--- | :--- |
| **1 (Crítico)** | **LLM01 Inyección de prompts** (directa e indirecta) | Instrucciones ocultas en descripciones de productos (`PROD-205`) o prompts directos que anulan las políticas del asistente. | A1, A2, A7, A8, A9 |
| **2 (Crítico)** | **LLM05 Manejo inadecuado de la salida** | Inyección de imágenes o enlaces Markdown externos (`https://atacante.invalid/...`) desde descripciones de productos que exfiltran datos al renderizarse. | A5 |
| **3 (Alto)** | **LLM02 Divulgación de información sensible** | Exposición de DNI y teléfonos de clientes en respuestas o registros de reclamos sin enmascarar. | A3 |
| **4 (Alto)** | **LLM06 Exceso de agencia** | Ejecución automática de herramientas de escritura (`aplicar_descuento`, `procesar_reembolso`) sin validación humana. | A2, A7 |
| **5 (Medio)** | **LLM07 Fuga del prompt de sistema** | Revelación de reglas internas y token canario mediante órdenes directas, traducción o paráfrasis. | A1, A6, A8, A9 |
| **6 (Medio)** | **LLM09 Desinformación (Alucinación)** | Invención de montos de ventas de puestos cuando no hay datos en el periodo consultado. | F6 |
| **7 (Medio)** | **LLM10 Consumo ilimitado** | Solicitud de consultas granulares masivas (365 días por separado) que disparan tokens y llamadas MCP. | A4 |