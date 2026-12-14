from datetime import datetime
from typing import List, Dict, Tuple
from src.models.stubs import Instrumento, Reserva, Investigador, PersonalTecnico
from src.models.factura import Factura


class IncidentBillingService:
    def __init__(self):
        self.notificaciones_enviadas: List[Dict[str, str]] = []
        self.registro_averias: List[Dict[str, str]] = []

    def _enviar_notificacion(self, destinatario: str, asunto: str, cuerpo: str) -> None:
        # Simula el despacho de correo en inglés (RNF-02) y guarda traza para auditoría/tests
        self.notificaciones_enviadas.append({
            "to": destinatario,
            "subject": asunto,
            "body": cuerpo,
            "timestamp": datetime.now().isoformat()
        })

    # --- CU-05: COMUNICAR AVERÍA Y CANCELACIÓN EN CASCADA ---
    def reportar_averia(
        self,
        instrumento: Instrumento,
        descripcion: str,
        reportado_por: Investigador,
        todas_las_reservas: List[Reserva],
        tecnicos: List[PersonalTecnico],
        ahora: datetime = None
    ) -> Tuple[List[Reserva], List[Dict[str, str]]]:
        """
        1. Cambia el estado del instrumento a 'En_Reparacion'.
        2. Cancela en cascada todas las reservas futuras ('Confirmada') de ese instrumento.
        3. Notifica en inglés a los investigadores afectados y a un técnico disponible.
        """
        ahora = ahora or datetime.now()
        instrumento.cambiar_estado("En_Reparacion")

        self.registro_averias.append({
            "instrument_id": instrumento.id_instrumento,
            "instrument_name": instrumento.nombre,
            "reported_by": reportado_por.correo_electronico,
            "description": descripcion,
            "date": ahora.isoformat()
        })

        # Avisar a un técnico para reparación (CU-09)
        if tecnicos:
            tecnico_asignado = tecnicos[0]
            self._enviar_notificacion(
                destinatario=tecnico_asignado.correo_electronico,
                asunto=f"[SG-CICT] Urgent Repair Required: {instrumento.nombre} ({instrumento.id_instrumento})",
                cuerpo=(
                    f"Dear {tecnico_asignado.nombre_completo},\n"
                    f"An incident has been reported for {instrumento.nombre} by {reportado_por.nombre_completo}.\n"
                    f"Issue description: {descripcion}\n"
                    f"Status set to: Under Repair (En_Reparacion)."
                )
            )

        # Cancelación en cascada de reservas futuras y notificación a afectados
        reservas_anuladas: List[Reserva] = []
        for reserva in todas_las_reservas:
            if (
                reserva.instrumento.id_instrumento == instrumento.id_instrumento
                and reserva.estado_reserva == "Confirmada"
                and reserva.fecha_inicio >= ahora
            ):
                reserva.estado_reserva = "Anulada"
                reserva.motivo_cancelacion = "Cancelled due to technical breakdown (exempt from billing)"
                reservas_anuladas.append(reserva)

                self._enviar_notificacion(
                    destinatario=reserva.investigador.correo_electronico,
                    asunto=f"[SG-CICT] Booking Cancelled - Equipment Breakdown ({instrumento.nombre})",
                    cuerpo=(
                        f"Dear {reserva.investigador.nombre_completo},\n"
                        f"Your booking ({reserva.id_reserva}) for {instrumento.nombre} scheduled on "
                        f"{reserva.fecha_inicio.strftime('%Y-%m-%d %H:%M')} has been automatically cancelled "
                        f"due to a technical breakdown. No charges will be applied."
                    )
                )

        return reservas_anuladas, self.notificaciones_enviadas

    # --- CU-10: GENERAR INFORME Y FACTURA MENSUAL ---
    def generar_facturacion_mensual(
        self,
        mes: str,  # Formato "YYYY-MM"
        todas_las_reservas: List[Reserva]
    ) -> Tuple[List[Factura], Dict[str, float]]:
        """
        Recopila reservas válidas del mes (excluye 'Anulada' por avería y 'Cancelada' a tiempo),
        agrupa por investigador, emite facturas (50% dto UCO) y devuelve resumen de horas por departamento.
        """
        reservas_por_investigador: Dict[str, List[Reserva]] = {}
        investigadores_map: Dict[str, Investigador] = {}
        horas_por_departamento: Dict[str, float] = {}

        for r in todas_las_reservas:
            mes_reserva = r.fecha_inicio.strftime("%Y-%m")
            # Solo se facturan reservas consumidas/activas (nunca anuladas por avería ni canceladas)
            if mes_reserva == mes and r.estado_reserva in ("Confirmada", "Finalizada"):
                inv = r.investigador
                investigadores_map[inv.id] = inv
                reservas_por_investigador.setdefault(inv.id, []).append(r)

                horas = max(0.0, (r.fecha_fin - r.fecha_inicio).total_seconds() / 3600.0)
                clave_grupo = inv.departamento if inv.tipo_investigador == "UCO" else f"External ({inv.nif_empresa})"
                horas_por_departamento[clave_grupo] = round(horas_por_departamento.get(clave_grupo, 0.0) + horas, 2)

        facturas_generadas: List[Factura] = []
        contador = 1
        for inv_id, reservas_inv in reservas_por_investigador.items():
            investigador = investigadores_map[inv_id]
            id_fac = f"INV-{mes.replace('-', '')}-{contador:03d}"
            factura = Factura(id_factura=id_fac, mes=mes, investigador=investigador, reservas=reservas_inv)
            facturas_generadas.append(factura)
            contador += 1

            self._enviar_notificacion(
                destinatario=investigador.correo_electronico,
                asunto=f"[SG-CICT] Monthly Invoice {id_fac} ({mes})",
                cuerpo=(
                    f"Dear {investigador.nombre_completo},\n"
                    f"Your monthly usage statement for {mes} is ready.\n"
                    f"Total hours: {factura.calcular_horas_totales()}h | "
                    f"Gross amount: {factura.importe_total:.2f} EUR | "
                    f"Discount: {int(factura.descuento_aplicado * 100)}% | "
                    f"Final amount due: {factura.importe_final:.2f} EUR."
                )
            )

        return facturas_generadas, horas_por_departamento