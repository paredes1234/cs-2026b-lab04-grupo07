#!/usr/bin/env python3
"""Incorpora la sección MCP en el README sin sobrescribir el documento existente."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

MARCA_INICIO = '<!-- LAB11_E8_INICIO -->'
MARCA_FIN = '<!-- LAB11_E8_FIN -->'


def obtener_diagrama(archivo: Path) -> str:
    data = archivo.read_text(encoding='utf-8')
    bloque = re.search(r'```mermaid\s*(sequenceDiagram\b.*?)```', data, flags=re.S)
    contenido = bloque.group(1).strip() if bloque else data.strip()
    if not re.search(r'^\s*sequenceDiagram\b', contenido, flags=re.M):
        raise ValueError(f'El archivo no contiene un diagrama de secuencia Mermaid: {archivo}')
    if '```' in contenido:
        raise ValueError(f'El archivo contiene delimitadores Markdown inesperados: {archivo}')
    return contenido


def buscar_secuencia(raiz: Path) -> Path:
    area = raiz / 'agentes' / 'mcp'
    posibles = []
    for archivo in area.rglob('*.mmd'):
        if not archivo.is_file():
            continue
        try:
            obtener_diagrama(archivo)
        except (ValueError, UnicodeError):
            continue
        n = str(archivo).lower()
        if 'secuencia' not in n and 'trafico' not in n:
            continue
        puntos = (0 if 'e4_pedido_rio_seco' in n else 1, 0 if archivo.name == 'secuencia.mmd' else 1, len(n))
        posibles.append((puntos, archivo))
    if not posibles:
        raise FileNotFoundError(
            'No se encontró el diagrama Mermaid generado en E6. '
            'Localiza secuencia.mmd y repite indicando --secuencia RUTA; '
            'si no existe, genéralo primero con agentes/mcp/cliente/traza_mcp.py.'
        )
    posibles.sort(key=lambda par: par[0])
    return posibles[0][1]


def seccion(diagrama: str, ruta_diagrama: str) -> str:
    return f'''{MARCA_INICIO}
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
| Recurso plantilla | `sancamilo://adr/{{numero}}` | Lectura de ADR por número de tres cifras. |
| Prompt | `oferta_del_dia` | Preparar un texto de oferta basado en reglas y stock. |
| Prompt | `revisar_cambio` | Revisar un cambio de código tratando el diff como dato. |

Los contratos completos están en [`agentes/mcp/diseno/catalogo-mcp.md`](agentes/mcp/diseno/catalogo-mcp.md). No se exponen cobros por Yape, descuentos de inventario, notificaciones reales ni comandos arbitrarios. La única escritura crea un archivo nuevo de borrador.

### Conexión con un host

El equipo verificó el servidor con **Claude Code**. Desde la raíz del repositorio y con el SDK `mcp` instalado en el intérprete seleccionado, la configuración local `.mcp.json` puede declarar:

```json
{{
  "mcpServers": {{
    "sancamilo": {{
      "command": "python",
      "args": ["agentes/mcp/servidor_mcp/sancamilo_mcp.py"]
    }}
  }}
}}
```

Después de autorizar el servidor del proyecto en el host, se comprueba la conexión con `claude mcp list`. Para explorar el catálogo sin realizar transacciones, también puede utilizarse MCP Inspector:

```bash
npx @modelcontextprotocol/inspector python agentes/mcp/servidor_mcp/sancamilo_mcp.py
```

La aprobación de `registrar_pedido_borrador` debe exigirse mediante los permisos efectivos del host o la política del agente. El modo automático del host no ofrece por sí solo esa garantía. Las herramientas de consulta no requieren autorización de escritura.

### Diagrama de secuencia del flujo MCP

El siguiente diagrama procede del tráfico JSON-RPC registrado en E4 y procesado en E6, no de una secuencia dibujada manualmente. Archivo fuente: [`{ruta_diagrama}`]({ruta_diagrama}).

```mermaid
{diagrama}
```

Las pruebas de contrato y el análisis del catálogo están documentados en `agentes/mcp/pruebas/`. Los criterios de seguridad y sus hallazgos se encuentran en [`agentes/mcp/seguridad.md`](agentes/mcp/seguridad.md). Las decisiones de exposición, transporte y alternativas se documentan en [ADR-011](docs/architecture/adr/011-exposicion-mcp.md).
{MARCA_FIN}'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--secuencia', help='Ruta del archivo Mermaid de E6; si se omite, se detecta automáticamente')
    parser.add_argument('--revisar', action='store_true', help='Validar la secuencia y la ubicación sin modificar README')
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    readme = raiz / 'README.md'
    if not readme.is_file():
        print(f'ERROR: no existe {readme}', file=sys.stderr)
        return 1
    try:
        secuencia = Path(args.secuencia).expanduser() if args.secuencia else buscar_secuencia(raiz)
        if not secuencia.is_absolute():
            secuencia = (Path.cwd() / secuencia).resolve()
        if not secuencia.is_file():
            raise FileNotFoundError(f'No existe el archivo de secuencia {secuencia}')
        diagrama = obtener_diagrama(secuencia)
        ruta_relativa = secuencia.relative_to(raiz).as_posix()
    except (ValueError, FileNotFoundError, UnicodeError) as err:
        print(f'ERROR: {err}', file=sys.stderr)
        return 1

    contenido = readme.read_text(encoding='utf-8')
    existe_marca_inicio = MARCA_INICIO in contenido
    existe_marca_fin = MARCA_FIN in contenido
    if existe_marca_inicio != existe_marca_fin:
        print('ERROR: el README tiene solo una de las marcas de la sección; no se realizó ningún cambio.', file=sys.stderr)
        return 1
    if '## Servidor MCP (Lab 11)' in contenido and not existe_marca_inicio:
        print('ERROR: el README ya incluye una sección de Lab 11 sin las marcas del integrador; revisar manualmente.', file=sys.stderr)
        return 1

    print('README:', readme)
    print('Secuencia E6:', ruta_relativa)
    print('Diagrama Mermaid validado.')
    if args.revisar:
        return 0

    nuevo_bloque = seccion(diagrama, ruta_relativa)
    if existe_marca_inicio:
        patron = re.compile(re.escape(MARCA_INICIO) + r'.*?' + re.escape(MARCA_FIN), re.S)
        actual = patron.sub(lambda _: nuevo_bloque, contenido, count=1)
    else:
        actual = contenido.rstrip() + '\n\n' + nuevo_bloque + '\n'
    if actual != contenido:
        readme.write_text(actual, encoding='utf-8')
        print('Se integró la sección Servidor MCP (Lab 11).')
    else:
        print('La sección existente ya estaba actualizada.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
