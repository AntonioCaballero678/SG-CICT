import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

from src.services.booking_service import ServicioReservas, ReservaError

AHORA = datetime(2026, 12, 20, 9, 0)


def instrumento(id_="I1", requiere_tecnico=False, estado="Disponible"):
    return SimpleNamespace(
        id_instrumento=id_, requiere_tecnico=requiere_tecnico, estado=estado
    )


def tecnico(id_="T1"):
    return SimpleNamespace(id_tecnico=id_)


class TestReservarInstrumento(unittest.TestCase):
    def setUp(self):
        self.servicio = ServicioReservas()

    def reservar(self, instr, horas_antelacion, duracion=2, tec=None):
        inicio = AHORA + timedelta(hours=horas_antelacion)
        return self.servicio.reservar_instrumento(
            None, instr, inicio, inicio + timedelta(hours=duracion), AHORA, tec
        )

    def test_reserva_sin_tecnico_ok(self):  
        r = self.reservar(instrumento(), horas_antelacion=1)
        self.assertEqual(r.estado_reserva, "Confirmada")
        self.assertIn(r, self.servicio.reservas)

    def test_con_tecnico_48h_exactas_ok(self):  
        r = self.reservar(instrumento(requiere_tecnico=True), 48, tec=tecnico())
        self.assertEqual(r.estado_reserva, "Confirmada")

    def test_con_tecnico_47h_falla(self):  
        with self.assertRaises(ReservaError):
            self.reservar(instrumento(requiere_tecnico=True), 47, tec=tecnico())

    def test_requiere_tecnico_y_no_se_asigna(self):  
        with self.assertRaises(ReservaError):
            self.reservar(instrumento(requiere_tecnico=True), 72)

    def test_instrumento_no_disponible(self):  
        with self.assertRaises(ReservaError):
            self.reservar(instrumento(estado="En_Reparacion"), 5)

    def test_solapamiento_mismo_instrumento(self):  
        instr = instrumento()
        self.reservar(instr, 10)
        with self.assertRaises(ReservaError):
            self.reservar(instr, 11)

    def test_reservas_consecutivas_ok(self):  
        instr = instrumento()
        self.reservar(instr, 10, duracion=2)
        self.reservar(instr, 12, duracion=2)  
        self.assertEqual(len(self.servicio.reservas), 2)

    def test_tecnico_ocupado(self):  
        t = tecnico()
        self.reservar(instrumento("I1", True), 60, tec=t)
        with self.assertRaises(ReservaError):
            self.reservar(instrumento("I2", True), 61, tec=t)


if __name__ == "__main__":
    unittest.main()
