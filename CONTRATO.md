
from datetime import datetime
from typing import List, Optional

# --- MODELOS DE USUARIOS (Sergio) ---

class Usuario:
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, activo: bool = True):
        self.id = id
        self.nombre_completo = nombre_completo
        self.correo_electronico = correo_electronico
        self.contrasena = contrasena
        self.activo = activo  # Necesario para aprobar externos (CU-06 / CU-07)

    def iniciar_sesion(self, correo: str, contrasena: str) -> bool: ...
    def cerrar_sesion(self) -> None: ...

class Investigador(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str,
                 tipo_investigador: str, departamento: Optional[str] = None, nif_empresa: Optional[str] = None):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.tipo_investigador = tipo_investigador  # "UCO" | "Externo"
        self.departamento = departamento
        self.nif_empresa = nif_empresa

class PersonalTecnico(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str,
                 id_tecnico: str, especialidad: str):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.id_tecnico = id_tecnico
        self.especialidad = especialidad

class Administrador(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, nivel_acceso: str):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.nivel_acceso = nivel_acceso

class PersonalContable(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, num_empleado: str):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.num_empleado = num_empleado

# --- EQUIPAMIENTO Y LABORATORIOS (Sergio) ---

class Instrumento:
    def __init__(self, id_instrumento: str, nombre: str, caracteristicas: str,
                 requiere_tecnico: bool, tarifa_hora: float, estado: str = "Disponible"):
        self.id_instrumento = id_instrumento
        self.nombre = nombre
        self.caracteristicas = caracteristicas
        self.requiere_tecnico = requiere_tecnico
        self.tarifa_hora = tarifa_hora  # Necesario para que tú calcules facturas (CU-10)
        self.estado = estado  # "Disponible" | "En_Revision" | "En_Calibracion" | "En_Reparacion"

    def cambiar_estado(self, nuevo_estado: str) -> None: ...

class Laboratorio:
    def __init__(self, id_laboratorio: str, nombre: str, ubicacion: str, instrumentos: List[Instrumento] = None):
        self.id_laboratorio = id_laboratorio
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.instrumentos = instrumentos or []

    def listar_instrumentos(self) -> List[Instrumento]: ...

# --- RESERVAS (Luis) ---

class Reserva:
    def __init__(self, id_reserva: str, investigador: Investigador, instrumento: Instrumento,
                 fecha_inicio: datetime, fecha_fin: datetime, estado_reserva: str = "Confirmada",
                 tecnico: Optional[PersonalTecnico] = None):
        self.id_reserva = id_reserva
        self.investigador = investigador
        self.instrumento = instrumento
        self.tecnico = tecnico
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.estado_reserva = estado_reserva  # "Confirmada" | "Cancelada" | "Anulada" | "Finalizada"

    def cancelar_reserva(self, ahora: datetime) -> bool: ...
    def confirmar_reserva(self) -> None: ...

# --- FACTURACIÓN (Antonio) ---

class Factura:
    def __init__(self, id_factura: str, mes: str, investigador: Investigador, reservas: List[Reserva]):
        self.id_factura = id_factura
        self.mes = mes
        self.investigador = investigador
        self.reservas = reservas
        self.importe_total = 0.0
        self.descuento_aplicado = 0.50 if investigador.tipo_investigador == "UCO" else 0.0

    def calcular_importe(self) -> float: ...
