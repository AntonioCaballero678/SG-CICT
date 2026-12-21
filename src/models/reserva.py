from __future__ import annotations

from datetime import datetime, timedelta

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

HORAS_MIN_CANCELACION = 24 

class Reserva:
    def __init__(
        self,
        id_reserva: str,
        investigador: Investigador,
        instrumento: Instrumento,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        estado_reserva: str = "Confirmada",
        tecnico: Optional[PersonalTecnico] = None,
    ):
        self.id_reserva = id_reserva
        self.investigador = investigador
        self.instrumento = instrumento
        self.tecnico = tecnico
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.estado_reserva = estado_reserva

    def cancelar_reserva(self, ahora: datetime) -> bool:
        """Cancela la reserva si faltan al menos 24 h para su inicio.

        Devuelve True si se cancela; False si no se puede (y no cambia nada).
        """
        if self.estado_reserva != "Confirmada":
            return False
        antelacion = self.fecha_inicio - ahora
        if antelacion < timedelta(hours=HORAS_MIN_CANCELACION):
            return False
        self.estado_reserva = "Cancelada"
        return True

    def confirmar_reserva(self) -> None:
        self.estado_reserva = "Confirmada"
