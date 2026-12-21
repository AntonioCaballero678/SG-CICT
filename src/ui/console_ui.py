from datetime import datetime, timedelta
from typing import List, Optional
from src.models.stubs import (
    Usuario, Investigador, PersonalTecnico, PersonalContable, Instrumento, Reserva
)
from src.services.incident_billing_service import IncidentBillingService


class AdministradorStub(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, nivel_acceso: str = "FULL"):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.nivel_acceso = nivel_acceso


class ConsoleUI:
    def __init__(self, usuarios: List[Usuario], instrumentos: List[Instrumento], reservas: List[Reserva]):
        self.usuarios = usuarios
        self.instrumentos = instrumentos
        self.reservas = reservas
        self.incident_billing_service = IncidentBillingService()
        # RNF-04: Single concurrent user session lock
        self.sesion_activa: Optional[Usuario] = None

    def _header(self, title: str) -> None:
        print("\n" + "=" * 60)
        print(f"  SG-CICT | {title}")
        print("=" * 60)

    def _show_support_channel(self) -> None:
        # RNF-05: Direct support channel in English
        self._header("DIRECT SUPPORT & EMERGENCY CONTACT (RNF-05)")
        print("  Phone Support (24/7 Lab Desk): +34 957 21 80 00")
        print("  Live Support Email / Chat:     support-cict@uco.es")
        print("  Note: Use this channel for cancellations with < 24h notice.")
        input("\nPress Enter to continue...")

    def _show_privacy_policy(self) -> None:
        # RNF-01: Data protection policy in English
        self._header("PRIVACY POLICY & DATA PROTECTION (GDPR / LOPD)")
        print("  All personal and institutional data are processed strictly under")
        print("  European GDPR and Spanish LOPDGDD regulations solely for CICT")
        print("  equipment scheduling, technical supervision, and billing.")
        input("\nPress Enter to continue...")

    # --- MAIN ENTRY MENU ---
    def run(self) -> None:
        while True:
            self._header("SCIENTIFIC-TECHNICAL INSTRUMENTATION CENTER (UCO)")
            if self.sesion_activa is not None:
                print(f"  [BUSY - RNF-04] System locked by active session: {self.sesion_activa.nombre_completo}")
            print("  1. Sign In (CU-01)")
            print("  2. Request External Researcher Account (CU-06)")
            print("  3. Privacy Policy & Terms of Use (RNF-01)")
            print("  4. Direct Support Contact (RNF-05)")
            print("  0. Exit System")

            choice = input("\nSelect an option: ").strip()
            if choice == "1":
                self._login_flow()
            elif choice == "2":
                self._request_external_account()
            elif choice == "3":
                self._show_privacy_policy()
            elif choice == "4":
                self._show_support_channel()
            elif choice == "0":
                print("\nExiting SG-CICT. Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")

    # --- CU-01: LOGIN & SINGLE SESSION CONTROL (RNF-04) ---
    def _login_flow(self) -> None:
        if self.sesion_activa is not None:
            print("\n[ACCESS DENIED - RNF-04] Another user is currently using the system. Please wait.")
            return

        self._header("USER AUTHENTICATION (CU-01)")
        email = input("Email: ").strip()
        password = input("Password: ").strip()

        user = next((u for u in self.usuarios if u.correo_electronico == email and u.contrasena == password), None)
        if not user:
            print("\n[ERROR] Invalid credentials.")
            return
        if not user.activo:
            print("\n[PENDING APPROVAL] Your external account has not been activated by an Administrator yet.")
            return

        self.sesion_activa = user
        print(f"\nWelcome, {user.nombre_completo}!")
        try:
            if isinstance(user, Investigador):
                self._menu_researcher(user)
            elif isinstance(user, PersonalTecnico):
                self._menu_technician(user)
            elif isinstance(user, PersonalContable):
                self._menu_accountant(user)
            elif isinstance(user, AdministradorStub):
                self._menu_admin(user)
        finally:
            self.sesion_activa = None
            print("\nSession closed. System is now free for other users.")

    # --- CU-06: REQUEST EXTERNAL ACCOUNT ---
    def _request_external_account(self) -> None:
        self._header("EXTERNAL RESEARCHER ACCESS REQUEST (CU-06)")
        name = input("Full Name: ").strip()
        email = input("Corporate Email: ").strip()
        nif = input("Company Tax ID (CIF/NIF - mandatory): ").strip()
        consent = input("Do you accept the Privacy Policy (GDPR/LOPD)? (yes/no): ").strip().lower()

        if not name or not email or not nif or consent != "yes":
            print("\n[ERROR] All fields and Privacy Policy acceptance are mandatory.")
            return

        new_id = f"EXT-{len(self.usuarios) + 1:03d}"
        pending_user = Investigador(new_id, name, email, "pending123", "Externo", nif_empresa=nif)
        pending_user.activo = False
        self.usuarios.append(pending_user)
        print("\n[SUCCESS] Access request submitted. An Administrator will review and send your credentials.")

    # --- ROLE 1: RESEARCHER MENU (UCO & EXTERNAL) ---
    def _menu_researcher(self, researcher: Investigador) -> None:
        while True:
            self._header(f"RESEARCHER PANEL | {researcher.nombre_completo} ({researcher.tipo_investigador})")
            print("  1. View Available Instruments Catalog (RF-03)")
            print("  2. Book Scientific Instrument (CU-02)")
            print("  3. View My Bookings History (RF-03)")
            print("  4. Cancel Booking (>= 24h notice) (CU-03)")
            if researcher.tipo_investigador == "UCO":
                print("  5. Claim External Booking - UCO Priority (>= 7 days) (CU-04)")
            print("  6. Report Equipment Breakdown / Incident (CU-05)")
            print("  7. Direct Support Channel (RNF-05)")
            print("  0. Logout")

            opt = input("\nSelect an option: ").strip()
            if opt == "1":
                self._list_available_instruments()
            elif opt == "2":
                self._book_instrument_stub(researcher)
            elif opt == "3":
                self._list_my_bookings(researcher)
            elif opt == "4":
                self._cancel_booking_stub(researcher)
            elif opt == "5" and researcher.tipo_investigador == "UCO":
                self._claim_booking_stub(researcher)
            elif opt == "6":
                self._report_breakdown_ui(researcher)
            elif opt == "7":
                self._show_support_channel()
            elif opt == "0":
                break
            else:
                print("Invalid option.")

    def _list_available_instruments(self) -> None:
        self._header("SCIENTIFIC INSTRUMENTS CATALOG (AVAILABLE)")
        available = [i for i in self.instrumentos if i.estado == "Disponible"]
        if not available:
            print("  No instruments currently available.")
            return
        for i in available:
            sup = "Yes (48h advance required)" if i.requiere_tecnico else "No"
            print(f"  [{i.id_instrumento}] {i.nombre} | Rate: {i.tarifa_hora:.2f} EUR/h | Tech Supervision: {sup}")
            print(f"       Specs: {i.caracteristicas}")

    def _book_instrument_stub(self, researcher: Investigador) -> None:
        # Placeholder hook ready for Persona 1's BookingService
        self._list_available_instruments()
        inst_id = input("\nEnter Instrument ID to book: ").strip()
        inst = next((i for i in self.instrumentos if i.id_instrumento == inst_id and i.estado == "Disponible"), None)
        if not inst:
            print("[ERROR] Instrument not found or unavailable.")
            return
        date_str = input("Start date & time (YYYY-MM-DD HH:MM): ").strip()
        hours_str = input("Duration in hours (e.g. 2): ").strip()
        try:
            start_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
            hours = float(hours_str)
            if inst.requiere_tecnico and (start_dt - datetime.now()) < timedelta(hours=48):
                print("[ERROR - RF-04] Instruments requiring technical supervision must be booked at least 48h in advance.")
                return
            end_dt = start_dt + timedelta(hours=hours)
            new_res = Reserva(f"R-{len(self.reservas) + 1:03d}", researcher, inst, start_dt, end_dt, "Confirmada")
            self.reservas.append(new_res)
            print(f"[SUCCESS] Booking {new_res.id_reserva} confirmed for {inst.nombre}.")
        except ValueError:
            print("[ERROR] Invalid date or duration format.")

    def _list_my_bookings(self, researcher: Investigador) -> None:
        self._header(f"MY BOOKINGS | {researcher.nombre_completo}")
        mine = [r for r in self.reservas if r.investigador.id == researcher.id]
        if not mine:
            print("  You have no bookings.")
            return
        for r in mine:
            reason = f" ({r.motivo_cancelacion})" if r.motivo_cancelacion else ""
            print(f"  [{r.id_reserva}] {r.instrumento.nombre} | {r.fecha_inicio:%Y-%m-%d %H:%M} -> {r.fecha_fin:%H:%M} | Status: {r.estado_reserva}{reason}")

    def _cancel_booking_stub(self, researcher: Investigador) -> None:
        self._list_my_bookings(researcher)
        res_id = input("\nEnter Booking ID to cancel: ").strip()
        res = next((r for r in self.reservas if r.id_reserva == res_id and r.investigador.id == researcher.id), None)
        if not res or res.estado_reserva != "Confirmada":
            print("[ERROR] Active booking not found.")
            return
        if (res.fecha_inicio - datetime.now()) < timedelta(hours=24):
            print("[BLOCKED - RF-07] Less than 24h before start. Please contact Direct Support (Option 7).")
            return
        res.estado_reserva = "Cancelada"
        res.motivo_cancelacion = "Cancelled by user (>24h notice)"
        print(f"[SUCCESS] Booking {res.id_reserva} cancelled free of charge.")

    def _claim_booking_stub(self, uco_researcher: Investigador) -> None:
        self._header("CLAIM EXTERNAL BOOKING - UCO PRIORITY (CU-04)")
        claimable = [
            r for r in self.reservas
            if r.estado_reserva == "Confirmada" and r.investigador.tipo_investigador == "Externo"
        ]
        if not claimable:
            print("  No external bookings available to claim.")
            return
        for r in claimable:
            print(f"  [{r.id_reserva}] {r.instrumento.nombre} | {r.fecha_inicio:%Y-%m-%d %H:%M} | Holder: {r.investigador.nombre_completo}")
        res_id = input("\nEnter Booking ID to claim: ").strip()
        target = next((r for r in claimable if r.id_reserva == res_id), None)
        if not target:
            print("[ERROR] Invalid booking ID.")
            return
        if (target.fecha_inicio - datetime.now()) < timedelta(days=7):
            print("[DENIED - RF-05] Institutional priority claims require at least 7 full days notice.")
            return
        old_owner = target.investigador.nombre_completo
        target.investigador = uco_researcher
        print(f"[SUCCESS] Booking {target.id_reserva} reassigned to {uco_researcher.nombre_completo}. Notification sent to {old_owner}.")

    # --- CU-05 UI: REPORT BREAKDOWN ---
    def _report_breakdown_ui(self, researcher: Investigador) -> None:
        self._header("REPORT EQUIPMENT BREAKDOWN (CU-05)")
        operational = [i for i in self.instrumentos if i.estado != "En_Reparacion"]
        for i in operational:
            print(f"  [{i.id_instrumento}] {i.nombre} (Current status: {i.estado})")

        inst_id = input("\nEnter damaged Instrument ID: ").strip()
        inst = next((i for i in operational if i.id_instrumento == inst_id), None)
        if not inst:
            print("[ERROR] Instrument not found or already under repair.")
            return

        desc = input("Describe the technical fault observed: ").strip()
        if not desc:
            print("[ERROR] Description cannot be empty.")
            return

        tecnicos = [u for u in self.usuarios if isinstance(u, PersonalTecnico)]
        anuladas, notificaciones = self.incident_billing_service.reportar_averia(
            instrumento=inst,
            descripcion=desc,
            reportado_por=researcher,
            todas_las_reservas=self.reservas,
            tecnicos=tecnicos
        )
        print(f"\n[INCIDENT LOGGED] '{inst.nombre}' is now locked (Status: {inst.estado}).")
        print(f"  -> Future bookings automatically cancelled: {len(anuladas)}")
        for r in anuladas:
            print(f"     * {r.id_reserva} ({r.investigador.nombre_completo} - {r.fecha_inicio:%Y-%m-%d %H:%M})")
        print(f"  -> Automated English email alerts dispatched: {len(notificaciones)}")

    # --- ROLE 2: TECHNICIAN MENU (CU-08 / CU-09) ---
    def _menu_technician(self, tech: PersonalTecnico) -> None:
        while True:
            self._header(f"TECHNICAL STAFF PANEL | {tech.nombre_completo} ({tech.especialidad})")
            print("  1. View All Instruments & Status")
            print("  2. Update Instrument Maintenance/Repair Status (CU-09)")
            print("  0. Logout")
            opt = input("\nSelect an option: ").strip()
            if opt == "1":
                for i in self.instrumentos:
                    print(f"  [{i.id_instrumento}] {i.nombre} -> {i.estado}")
            elif opt == "2":
                inst_id = input("Instrument ID: ").strip()
                inst = next((i for i in self.instrumentos if i.id_instrumento == inst_id), None)
                if not inst:
                    print("[ERROR] Instrument not found.")
                    continue
                print("  States: 1. Disponible | 2. En_Revision | 3. En_Calibracion | 4. En_Reparacion")
                st_map = {"1": "Disponible", "2": "En_Revision", "3": "En_Calibracion", "4": "En_Reparacion"}
                st = st_map.get(input("New state: ").strip())
                if st:
                    inst.cambiar_estado(st)
                    print(f"[SUCCESS] {inst.nombre} updated to {inst.estado}.")
            elif opt == "0":
                break

    # --- ROLE 3: ACCOUNTANT MENU (CU-10) ---
    def _menu_accountant(self, accountant: PersonalContable) -> None:
        while True:
            self._header(f"ACCOUNTING PANEL | {accountant.nombre_completo} (ID: {accountant.num_empleado})")
            print("  1. Generate Monthly Usage Report & Invoices (CU-10)")
            print("  0. Logout")
            opt = input("\nSelect an option: ").strip()
            if opt == "1":
                mes = input("Enter billing month (YYYY-MM, e.g. 2026-12): ").strip()
                facturas, resumen_deptos = self.incident_billing_service.generar_facturacion_mensual(
                    mes=mes, todas_las_reservas=self.reservas
                )
                self._header(f"MONTHLY USAGE REPORT & INVOICES ({mes})")
                print("  --- Hours by Department / External Entity ---")
                if not resumen_deptos:
                    print("  No billable usage recorded for this month.")
                for grupo, horas in resumen_deptos.items():
                    print(f"  * {grupo}: {horas:.2f} hours")

                print("\n  --- Issued Invoices ---")
                for f in facturas:
                    tipo = f.investigador.tipo_investigador
                    print(
                        f"  [{f.id_factura}] {f.investigador.nombre_completo} ({tipo}) | "
                        f"Hours: {f.calcular_horas_totales()}h | Gross: {f.importe_total:.2f} EUR | "
                        f"Discount: {int(f.descuento_aplicado * 100)}% | FINAL DUE: {f.importe_final:.2f} EUR"
                    )
            elif opt == "0":
                break

    # --- ROLE 4: ADMINISTRATOR MENU (CU-07) ---
    def _menu_admin(self, admin: AdministradorStub) -> None:
        while True:
            self._header(f"ADMINISTRATOR PANEL | {admin.nombre_completo}")
            print("  1. Review & Approve Pending External Users (CU-07)")
            print("  0. Logout")
            opt = input("\nSelect an option: ").strip()
            if opt == "1":
                pending = [u for u in self.usuarios if not u.activo]
                if not pending:
                    print("  No pending external account requests.")
                    continue
                for u in pending:
                    print(f"  [{u.id}] {u.nombre_completo} | Email: {u.correo_electronico}")
                uid = input("Enter User ID to approve: ").strip()
                target = next((u for u in pending if u.id == uid), None)
                if target:
                    new_pass = input("Assign initial password: ").strip() or "cict2026"
                    target.contrasena = new_pass
                    target.activo = True
                    print(f"[SUCCESS] Account {target.id} activated. Credentials sent to {target.correo_electronico}.")
            elif opt == "0":
                break