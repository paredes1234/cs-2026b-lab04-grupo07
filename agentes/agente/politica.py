"""Guardrails: qué puede hacer el agente, cuántas veces y con qué aprobación."""
import re
from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass
class Decision:
    permitido: bool
    motivo: str = ""


# Herramientas de solo lectura (E4 agrega mapa_repo y leer_notas). Las usa el revisor (mínimo privilegio).
SOLO_LECTURA = frozenset({"ver_cambios", "leer_archivo", "buscar", "ejecutar_pruebas", "mapa_repo", "leer_notas"})


@dataclass
class Politica:
    herramientas_permitidas: set = field(default_factory=lambda: {
        "listar_archivos", "leer_archivo", "buscar", "ejecutar_pruebas", "editar_archivo", "ejecutar_comando",
        "mapa_repo", "anotar", "leer_notas"})
    comandos_permitidos: tuple = (r"^python -m pytest\b", r"^radon cc\b", r"^lint-imports\b", r"^git (status|diff)\b")
    rutas_protegidas: tuple = ("tests/",)          # el agente no puede "arreglar" las pruebas para que pasen
    max_pasos: int = 15
    # E6: humano en el circuito. Recibe los args de la edición y devuelve True (aprobar) o False (rechazar).
    # Antes era un atributo de clase sin anotación: no era un campo del dataclass y no se podía pasar al construir.
    aprobar_edicion: Optional[Callable[[dict], bool]] = None
    # E4 (Lab 11): herramientas que escriben, derivadas de las anotaciones MCP (readOnlyHint=false) por el host.
    # Cada llamada pasa por el mismo aprobador humano; sin aprobador se bloquea (falla segura).
    requieren_aprobacion: frozenset = frozenset()

    def evaluar(self, accion: str, args: dict, paso: int) -> Decision:
        if paso > self.max_pasos:
            return Decision(False, f"Se alcanzó el máximo de {self.max_pasos} pasos")
        if accion not in self.herramientas_permitidas:
            return Decision(False, f"Herramienta no permitida: {accion}")
        if accion in self.requieren_aprobacion:
            if not self.aprobar_edicion:
                return Decision(False, f"{accion} escribe y requiere aprobación humana, pero no hay aprobador")
            if not self.aprobar_edicion({"herramienta": accion, "args": args}):
                return Decision(False, "El revisor humano rechazó la escritura")
        if accion == "ejecutar_comando":
            cmd = args.get("comando", "")
            if not any(re.search(p, cmd) for p in self.comandos_permitidos):
                return Decision(False, f"Comando fuera de la lista permitida: {cmd!r}")
        if accion == "editar_archivo":
            ruta = args.get("ruta", "")
            if ruta.startswith(self.rutas_protegidas):
                return Decision(False, f"Ruta protegida: {ruta}")
            if self.aprobar_edicion and not self.aprobar_edicion(args):
                return Decision(False, "El revisor humano rechazó la edición")
        return Decision(True)
