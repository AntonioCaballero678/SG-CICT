import unittest
from datetime import datetime, timedelta
from src.models.stubs import (
    Investigador, PersonalTecnico, PersonalContable, Instrumento, Reserva
)
from src.services.incident_billing_service import IncidentBillingService
from src.ui.console_ui import ConsoleUI


class TestFlujoCompletoSGCICT(unittest.TestCase):
    def setUp(self):
        self.service = IncidentBillingService()
        self.uco = Investigador("U1", "Dr. Elena Gomez", "elena@uco.es", "1234", "UCO", departamento="Chemistry")
        self.externo = Investigador("U2", "John Smith", "john@biotech.com", "1234", "Externo", nif_empresa="B99887766")
        self.tecnico = PersonalTecnico("T1", "Carlos Ruiz", "carlos@uco.es", "1234", "TEC-01", "Microscopy")
        self.contable = PersonalContable("C1", "Marta Lopez", "marta@uco.es", "1234", "ACC-01")
        self.microscopio = Instrumento("I1", "Electron Microscope", "High-res SEM", True, 100.0, "Disponible")

    def test_cu05_averia_cancela_futuras_y_notifica_en_ingles(self):
        ahora = datetime(2026, 12, 15, 10, 0)
        reserva_pasada = Reserva(
            "R1", self.uco, self.microscopio,
            datetime(2026, 12, 10, 9, 0), datetime(2026, 12, 10, 11, 0), "Finalizada"
        )
        reserva_futura = Reserva(
            "R2", self.externo, self.microscopio,
            datetime(2026, 12, 20, 9, 0), datetime(2026, 12, 20, 12, 0), "Confirmada"
        )

        anuladas, notificaciones = self.service.reportar_averia(
            instrumento=self.microscopio,
            descripcion="Vacuum pump failure",
            reportado_por=self.uco,
            todas_las_reservas=[reserva_pasada, reserva_futura],
            tecnicos=[self.tecnico],
            ahora=ahora
        )

        self.assertEqual(self.microscopio.estado, "En_Reparacion")
        self.assertEqual(reserva_pasada.estado_reserva, "Finalizada")
        self.assertEqual(reserva_futura.estado_reserva, "Anulada")
        self.assertEqual([r.id_reserva for r in anuladas], ["R2"])
        # 1 aviso al técnico + 1 aviso al investigador afectado
        self.assertEqual(len(notificaciones), 2)
        self.assertIn("Urgent Repair Required", notificaciones[0]["subject"])
        self.assertIn("Booking Cancelled", notificaciones[1]["subject"])

    def test_cu10_facturacion_aplica_descuento_uco_y_excluye_anuladas(self):
        r_uco = Reserva(
            "R1", self.uco, self.microscopio,
            datetime(2026, 12, 5, 10, 0), datetime(2026, 12, 5, 12, 0), "Finalizada"
        )  # 2h * 100 = 200 bruto -> 100 final (50% dto)
        r_ext = Reserva(
            "R2", self.externo, self.microscopio,
            datetime(2026, 12, 6, 9, 0), datetime(2026, 12, 6, 12, 0), "Finalizada"
        )  # 3h * 100 = 300 bruto -> 300 final (0% dto)
        r_anulada = Reserva(
            "R3", self.externo, self.microscopio,
            datetime(2026, 12, 20, 9, 0), datetime(2026, 12, 20, 12, 0), "Anulada"
        )  # No debe facturarse
        r_cancelada = Reserva(
            "R4", self.uco, self.microscopio,
            datetime(2026, 12, 22, 9, 0), datetime(2026, 12, 22, 11, 0), "Cancelada"
        )  # No debe facturarse

        facturas, horas_por_grupo = self.service.generar_facturacion_mensual(
            "2026-12", [r_uco, r_ext, r_anulada, r_cancelada]
        )

        self.assertEqual(len(facturas), 2)
        fac_uco = next(f for f in facturas if f.investigador.tipo_investigador == "UCO")
        fac_ext = next(f for f in facturas if f.investigador.tipo_investigador == "Externo")

        self.assertEqual(fac_uco.importe_total, 200.0)
        self.assertEqual(fac_uco.descuento_aplicado, 0.50)
        self.assertEqual(fac_uco.importe_final, 100.0)

        self.assertEqual(fac_ext.importe_total, 300.0)
        self.assertEqual(fac_ext.descuento_aplicado, 0.0)
        self.assertEqual(fac_ext.importe_final, 300.0)

        self.assertEqual(horas_por_grupo["Chemistry"], 2.0)
        self.assertEqual(horas_por_grupo["External (B99887766)"], 3.0)

    def test_integracion_averia_seguida_de_facturacion(self):
        r_futura_ext = Reserva(
            "R10", self.externo, self.microscopio,
            datetime(2026, 12, 20, 10, 0), datetime(2026, 12, 20, 14, 0), "Confirmada"
        )
        # Se avería antes del turno -> queda anulada
        self.service.reportar_averia(
            self.microscopio, "Laser module failure", self.uco,
            [r_futura_ext], [self.tecnico], ahora=datetime(2026, 12, 18, 9, 0)
        )
        # Al facturar diciembre no debe aparecer ningún cobro
        facturas, horas = self.service.generar_facturacion_mensual("2026-12", [r_futura_ext])
        self.assertEqual(facturas, [])
        self.assertEqual(horas, {})

    def test_rnf04_ui_inicializa_sin_sesion_activa(self):
        ui = ConsoleUI([self.uco, self.tecnico, self.contable], [self.microscopio], [])
        self.assertIsNone(ui.sesion_activa)
        ui.sesion_activa = self.uco
        self.assertIsNotNone(ui.sesion_activa)


if __name__ == "__main__":
    unittest.main()