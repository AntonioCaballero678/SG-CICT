import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

from src.services.booking_service import ServicioReservas, ReservaError

AHORA = datetime(2026, 12, 20, 9, 0)
UCO = SimpleNamespace(tipo_investigador="UCO")
EXTERNO = SimpleNamespace(tipo_investigador="Externo")
INSTR = SimpleNamespace(id_instrumento="I1", requiere_tecnico=False, estado="Disponible")


class TestReclamarInstrumento(unittest.TestCase):
    def setUp(self):
        self.servicio = ServicioReservas()
        self.inicio = AHORA + timedelta(days=10)
        self.fin = self.inicio + timedelta(hours=2)

    def reservar_externo(self):
        return self.servicio.reservar_instrumento(
            EXTERNO, INSTR, self.inicio, self.fin, AHORA
        )

    def reclamar(self, quien=UCO, inicio=None):
        inicio = inicio or self.inicio
        return self.servicio.reclamar_instrumento(
            quien, INSTR, inicio, inicio + timedelta(hours=2), AHORA
        )

    def test_uco_anula_reserva_de_externo(self): 
        externa = self.reservar_externo()
        nueva = self.reclamar()
        self.assertEqual(externa.estado_reserva, "Anulada")
        self.assertEqual(nueva.estado_reserva, "Confirmada")

    def test_reclamar_con_exactamente_7_dias_ok(self): 
        inicio = AHORA + timedelta(days=7)
        self.reclamar(inicio=inicio)
        self.assertEqual(len(self.servicio.reservas), 1)

    def test_reclamar_con_menos_de_7_dias_falla(self):  
        inicio = AHORA + timedelta(days=6, hours=23)
        with self.assertRaises(ReservaError):
            self.reclamar(inicio=inicio)

    def test_externo_no_puede_reclamar(self): 
        with self.assertRaises(ReservaError):
            self.reclamar(quien=EXTERNO)

    def test_no_se_puede_reclamar_sobre_otro_uco(self):  
        self.servicio.reservar_instrumento(UCO, INSTR, self.inicio, self.fin, AHORA)
        with self.assertRaises(ReservaError):
            self.reclamar()

    def test_si_falla_se_restaura_la_reserva_externa(self):  
        externa = self.reservar_externo()
        instr_roto = SimpleNamespace(
            id_instrumento="I1", requiere_tecnico=True, estado="Disponible"
        )  
        with self.assertRaises(ReservaError):
            self.servicio.reclamar_instrumento(
                UCO, instr_roto, self.inicio, self.fin, AHORA
            )
        self.assertEqual(externa.estado_reserva, "Confirmada")


if __name__ == "__main__":
    unittest.main()
