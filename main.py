from datetime import datetime, timedelta
from src.models.stubs import Investigador, PersonalTecnico, PersonalContable, Instrumento, Reserva
from src.ui.console_ui import ConsoleUI, AdministradorStub


def seed_demo_data():
    now = datetime.now()

    usuarios = [
        Investigador("U1", "Dr. Elena Gomez", "elena@uco.es", "1234", "UCO", departamento="Chemistry"),
        Investigador("U2", "John Smith", "john@biotech.com", "1234", "Externo", nif_empresa="B99887766"),
        PersonalTecnico("T1", "Carlos Ruiz", "carlos@uco.es", "1234", "TEC-01", "Electron Microscopy"),
        PersonalContable("C1", "Marta Lopez", "marta@uco.es", "1234", "ACC-01"),
        AdministradorStub("A1", "Admin CICT", "admin@uco.es", "admin", "SUPERADMIN"),
    ]

    instrumentos = [
        Instrumento("I1", "JEOL Electron Microscope", "High-resolution TEM/SEM", True, 120.0, "Disponible"),
        Instrumento("I2", "Bruker X-Ray Diffractometer", "Powder XRD analyzer", True, 90.0, "Disponible"),
        Instrumento("I3", "UV-Vis Spectrophotometer", "Standard optical bench", False, 30.0, "Disponible"),
    ]

    # Preloaded bookings for the current month so CU-04, CU-05, and CU-10 can be tested immediately
    mes_actual_inicio = now.replace(day=5, hour=10, minute=0, second=0, microsecond=0)
    futura_10_dias = (now + timedelta(days=10)).replace(hour=9, minute=0, second=0, microsecond=0)

    reservas = [
        Reserva("R1", usuarios[0], instrumentos[0], mes_actual_inicio, mes_actual_inicio + timedelta(hours=2), "Finalizada"),
        Reserva("R2", usuarios[1], instrumentos[1], mes_actual_inicio + timedelta(days=1), mes_actual_inicio + timedelta(days=1, hours=3), "Finalizada"),
        Reserva("R3", usuarios[1], instrumentos[0], futura_10_dias, futura_10_dias + timedelta(hours=2), "Confirmada"),
    ]

    return usuarios, instrumentos, reservas


if __name__ == "__main__":
    usuarios, instrumentos, reservas = seed_demo_data()
    app = ConsoleUI(usuarios, instrumentos, reservas)
    app.run()