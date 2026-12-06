---
description: Implementa una sola tarea de HU-12 con TDD y compuertas
---
Lee AGENTS.md y specs/hu-12/spec.md, plan.md y tasks.md.
Trabaja exclusivamente en la tarea ${input:tarea}.
1. Conserva las pruebas de T1; confirma que fallan antes de implementar.
2. Reutiliza Pedido, PedidoPuesto, LineaPedido y su calcular_subtotal().
3. Implementa lo mínimo y ejecuta:
   python -m pytest -q tests/test_lab12_resumen_ventas.py
   python calidad/verificar.py src.reportes.resumen_ventas --pruebas tests/test_lab12_resumen_ventas.py
4. No agregues dependencias ni modifiques las pruebas para ocultar fallos.
5. Resume archivos, resultados de ejecución y riesgos pendientes.
