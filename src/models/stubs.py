from datetime import datetime
from typing import Optional


class Usuario:
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, activo: bool = True):
        self.id = id
        self.nombre_completo = nombre_completo
        self.correo_electronico = correo_electronico
        self.contrasena = contrasena
        self.activo = activo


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


class PersonalContable(Usuario):
    def __init__(self, id: str, nombre_completo: str, correo_electronico: str, contrasena: str, num_empleado: str):
        super().__init__(id, nombre_completo, correo_electronico, contrasena)
        self.num_empleado = num_empleado


class Instrumento:
    def __init__(self, id_instrumento: str, nombre: str, caracteristicas: str,
                 requiere_tecnico: bool, tarifa_hora: float, estado: str = "Disponible"):
        self.id_instrumento = id_instrumento
        self.nombre = nombre
        self.caracteristicas = caracteristicas
        self.requiere_tecnico = requiere_tecnico
        self.tarifa_hora = tarifa_hora
        self.estado = estado  # "Disponible" | "En_Revision" | "En_Calibracion" | "En_Reparacion"

    def cambiar_estado(self, nuevo_estado: str) -> None:
        self.estado = nuevo_estado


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
        self.motivo_cancelacion: Optional[str] = None