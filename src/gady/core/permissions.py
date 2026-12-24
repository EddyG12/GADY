"""Política inicial de autorización para operaciones sensibles."""

from dataclasses import dataclass


SENSITIVE_ACTIONS = frozenset({
    "execute_command",
    "delete_file",
    "modify_system",
    "send_message",
    "financial_operation",
})


@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    requires_confirmation: bool
    reason: str


class PermissionManager:
    """Deniega por defecto acciones sensibles hasta recibir confirmación."""

    def evaluate(self, action: str, confirmed: bool = False) -> PermissionDecision:
        if action not in SENSITIVE_ACTIONS:
            return PermissionDecision(True, False, "Acción no clasificada como sensible.")
        if confirmed:
            return PermissionDecision(True, False, "Confirmación explícita recibida.")
        return PermissionDecision(
            False, True, "Esta acción requiere confirmación explícita del usuario."
        )
