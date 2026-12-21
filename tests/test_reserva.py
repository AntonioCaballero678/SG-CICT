import unittest
from datetime import datetime, timedelta

from src.models.reserva import Reserva

class TestCancelarReserva(unittest.TestCase):
    def setUp(self):
        self.inicio = datetime(2026, 12, 21, 10, 0)
        self.reserva = Reserva(
            "R1", None, None, self.inicio, self.inicio + timedelta(hours=2)
        )

    def test_cancela_con_mas_de_24h(self):  
        ahora = self.inicio - timedelta(hours=25)
        self.assertTrue(self.reserva.cancelar_reserva(ahora))
        self.assertEqual(self.reserva.estado_reserva, "Cancelada")

    def test_cancela_con_exactamente_24h(self): 
        ahora = self.inicio - timedelta(hours=24)
        self.assertTrue(self.reserva.cancelar_reserva(ahora))

    def test_no_cancela_con_menos_de_24h(self):  
        ahora = self.inicio - timedelta(hours=23, minutes=59)
        self.assertFalse(self.reserva.cancelar_reserva(ahora))
        self.assertEqual(self.reserva.estado_reserva, "Confirmada")

    def test_no_cancela_reserva_ya_cancelada(self):  
        self.reserva.estado_reserva = "Cancelada"
        ahora = self.inicio - timedelta(days=5)
        self.assertFalse(self.reserva.cancelar_reserva(ahora))

if __name__ == "__main__":
    unittest.main()
