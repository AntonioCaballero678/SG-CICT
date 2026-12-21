from typing import List
from src.models.stubs import Investigador, Reserva


class Factura:
    def __init__(self, id_factura: str, mes: str, investigador: Investigador, reservas: List[Reserva]):
        self.id_factura = id_factura
        self.mes = mes  # Formato "YYYY-MM", ej. "2026-12"
        self.investigador = investigador
        self.reservas = reservas
        self.importe_total: float = 0.0
        self.descuento_aplicado: float = 0.50 if investigador.tipo_investigador == "UCO" else 0.0
        self.importe_final: float = self.calcular_importe()

    def calcular_horas_totales(self) -> float:
        horas = 0.0
        for r in self.reservas:
            duracion = (r.fecha_fin - r.fecha_inicio).total_seconds() / 3600.0
            if duracion > 0:
                horas += duracion
        return round(horas, 2)

    def calcular_importe(self) -> float:
        bruto = 0.0
        for r in self.reservas:
            horas = (r.fecha_fin - r.fecha_inicio).total_seconds() / 3600.0
            if horas > 0:
                bruto += horas * r.instrumento.tarifa_hora
        self.importe_total = round(bruto, 2)
        self.importe_final = round(bruto * (1.0 - self.descuento_aplicado), 2)
        return self.importe_final