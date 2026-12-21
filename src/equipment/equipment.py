from enum import Enum
from typing import List, Optional


class EstadoInstrumento(str, Enum):
    DISPONIBLE = "Disponible"
    EN_REVISION = "En_Revision"
    EN_CALIBRACION = "En_Calibracion"
    EN_REPARACION = "En_Reparacion"


TRANSICIONES_VALIDAS: dict[EstadoInstrumento, set[EstadoInstrumento]] = {
    EstadoInstrumento.DISPONIBLE: {
        EstadoInstrumento.EN_REVISION,
        EstadoInstrumento.EN_CALIBRACION,
        EstadoInstrumento.EN_REPARACION,
    },
    EstadoInstrumento.EN_REVISION: {
        EstadoInstrumento.DISPONIBLE,
        EstadoInstrumento.EN_REPARACION,
    },
    EstadoInstrumento.EN_CALIBRACION: {
        EstadoInstrumento.DISPONIBLE,
        EstadoInstrumento.EN_REPARACION,
    },
    EstadoInstrumento.EN_REPARACION: {
        EstadoInstrumento.EN_REVISION,
        EstadoInstrumento.DISPONIBLE,
    },
}


class Instrumento:
    def __init__(
        self,
        id_instrumento: str,
        nombre: str,
        caracteristicas: str,
        requiere_tecnico: bool,
        tarifa_hora: float,
        estado: EstadoInstrumento | str = EstadoInstrumento.DISPONIBLE,
    ) -> None:
        self.id_instrumento = id_instrumento
        self.nombre = nombre
        self.caracteristicas = caracteristicas
        self.requiere_tecnico = requiere_tecnico
        self.tarifa_hora = tarifa_hora
        self.estado = (
            estado if isinstance(estado, EstadoInstrumento) else EstadoInstrumento(estado)
        )

    def cambiar_estado(self, nuevo_estado: EstadoInstrumento | str) -> None:
        destino = (
            nuevo_estado
            if isinstance(nuevo_estado, EstadoInstrumento)
            else EstadoInstrumento(nuevo_estado)
        )
        if destino == self.estado:
            return
        if destino not in TRANSICIONES_VALIDAS[self.estado]:
            raise ValueError(
                f"Transición no permitida: {self.estado.value} -> {destino.value}"
            )
        self.estado = destino


class Laboratorio:
    def __init__(
        self,
        id_laboratorio: str,
        nombre: str,
        ubicacion: str,
        instrumentos: Optional[List[Instrumento]] = None,
    ) -> None:
        self.id_laboratorio = id_laboratorio
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.instrumentos: List[Instrumento] = list(instrumentos) if instrumentos else []

    def listar_instrumentos(self) -> List[Instrumento]:
        return list(self.instrumentos)