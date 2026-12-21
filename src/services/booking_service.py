from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional

from src.models.reserva import Reserva

HORAS_MIN_CON_TECNICO = 48

DIAS_MIN_RECLAMACION_UCO = 7

class ReservaError(Exception):
    """Se lanza cuando una reserva incumple alguna regla de negocio."""


class ServicioReservas:
    def __init__(self) -> None:
        self.reservas: List[Reserva] = []

    def reservar_instrumento(
        self,
        investigador,
        instrumento,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        ahora: datetime,
        tecnico=None,
    ) -> Reserva:
        if fecha_fin <= fecha_inicio:
            raise ReservaError("La fecha de fin debe ser posterior a la de inicio")
        if fecha_inicio <= ahora:
            raise ReservaError("No se puede reservar en el pasado")
        if instrumento.estado != "Disponible":
            raise ReservaError("El instrumento no está disponible")

        if instrumento.requiere_tecnico:
            if tecnico is None:
                raise ReservaError("Este instrumento requiere un técnico")
            if fecha_inicio - ahora < timedelta(hours=HORAS_MIN_CON_TECNICO):
                raise ReservaError("Con técnico se requieren 48 h de antelación")

        for r in self.reservas:
            if not self._solapa(r, fecha_inicio, fecha_fin):
                continue
            if r.instrumento.id_instrumento == instrumento.id_instrumento:
                raise ReservaError("El instrumento ya está reservado en ese horario")
            if (
                tecnico is not None
                and r.tecnico is not None
                and r.tecnico.id_tecnico == tecnico.id_tecnico
            ):
                raise ReservaError("El técnico no está disponible en ese horario")

        reserva = Reserva(
            f"R{len(self.reservas) + 1}",
            investigador,
            instrumento,
            fecha_inicio,
            fecha_fin,
            "Confirmada",
            tecnico,
        )
        self.reservas.append(reserva)
        return reserva

    def reclamar_instrumento(
        self,
        investigador,
        instrumento,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        ahora: datetime,
        tecnico=None,
    ) -> Reserva:
        """Un investigador UCO reclama un hueco ocupado por reservas de externos."""
        if investigador.tipo_investigador != "UCO":
            raise ReservaError("Solo los investigadores UCO pueden reclamar")
        if fecha_inicio - ahora < timedelta(days=DIAS_MIN_RECLAMACION_UCO):
            raise ReservaError("La reclamación requiere 7 días de antelación")

        conflictos = [
            r
            for r in self.reservas
            if r.instrumento.id_instrumento == instrumento.id_instrumento
            and self._solapa(r, fecha_inicio, fecha_fin)
        ]
        if any(r.investigador.tipo_investigador == "UCO" for r in conflictos):
            raise ReservaError("No se puede reclamar sobre una reserva de otro UCO")

        for r in conflictos:
            r.estado_reserva = "Anulada"
        try:
            return self.reservar_instrumento(
                investigador, instrumento, fecha_inicio, fecha_fin, ahora, tecnico
            )
        except ReservaError:
            for r in conflictos:  
                r.estado_reserva = "Confirmada"
            raise

    @staticmethod
    def _solapa(reserva: Reserva, inicio: datetime, fin: datetime) -> bool:
        return (
            reserva.estado_reserva == "Confirmada"
            and reserva.fecha_inicio < fin
            and inicio < reserva.fecha_fin
        )

    def supervisar_instrumentos(self, instrumentos, ahora: datetime, estado=None):
        """Resumen del estado de cada instrumento (opcionalmente filtrado por estado)."""
        resumen = []
        for instr in instrumentos:
            if estado is not None and instr.estado != estado:
                continue
            confirmadas = [
                r
                for r in self.reservas
                if r.estado_reserva == "Confirmada"
                and r.instrumento.id_instrumento == instr.id_instrumento
            ]
            resumen.append(
                {
                    "id_instrumento": instr.id_instrumento,
                    "nombre": instr.nombre,
                    "estado": instr.estado,
                    "en_uso": any(r.fecha_inicio <= ahora < r.fecha_fin for r in confirmadas),
                    "reservas_proximas": sum(1 for r in confirmadas if r.fecha_inicio > ahora),
                }
            )
        return resumen
