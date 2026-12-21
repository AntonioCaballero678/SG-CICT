from enum import Enum
from typing import Optional


class TipoInvestigador(str, Enum):
    UCO = "UCO"
    EXTERNO = "Externo"


class Usuario:
    def __init__(self,
        id: str,
        nombre_completo: str,
        correo_electronico: str,
        contrasena: str,
        activo: bool = True,
    ) -> None:
        self.id = id
        self.nombre_completo = nombre_completo
        self.correo_electronico = correo_electronico
        self.contrasena = contrasena
        self.activo = activo
        self.sesion_iniciada = False

    def iniciar_sesion(self, correo: str, contrasena: str) -> bool:
        if not self.activo:
            return False
        if self.correo_electronico == correo and self.contrasena == contrasena:
            self.sesion_iniciada = True
            return True
        return False

    def cerrar_sesion(self) -> None:
        self.sesion_iniciada = False


class Investigador(Usuario):
    def __init__(self,
        id: str,
        nombre_completo: str,
        correo_electronico: str,
        contrasena: str,
        tipo_investigador: TipoInvestigador | str,
        departamento: Optional[str] = None,
        nif_empresa: Optional[str] = None,
        activo: bool = True,
    ) -> None:
        super().__init__(id, nombre_completo, correo_electronico, contrasena, activo=activo)
        self.tipo_investigador = (
            tipo_investigador
            if isinstance(tipo_investigador, TipoInvestigador)
            else TipoInvestigador(tipo_investigador)
        )
        self.departamento = departamento
        self.nif_empresa = nif_empresa


class PersonalTecnico(Usuario):
    def __init__(self,
        id: str,
        nombre_completo: str,
        correo_electronico: str,
        contrasena: str,
        id_tecnico: str,
        especialidad: str,
        activo: bool = True,
    ) -> None:
        super().__init__(id, nombre_completo, correo_electronico, contrasena, activo=activo)
        self.id_tecnico = id_tecnico
        self.especialidad = especialidad


class Administrador(Usuario):
    def __init__(self,
        id: str,
        nombre_completo: str,
        correo_electronico: str,
        contrasena: str,
        nivel_acceso: str,
        activo: bool = True,
    ) -> None:
        super().__init__(id, nombre_completo, correo_electronico, contrasena, activo=activo)
        self.nivel_acceso = nivel_acceso


class PersonalContable(Usuario):
    def __init__(self,
        id: str,
        nombre_completo: str,
        correo_electronico: str,
        contrasena: str,
        num_empleado: str,
        activo: bool = True,
    ) -> None:
        super().__init__(id, nombre_completo, correo_electronico, contrasena, activo=activo)
        self.num_empleado = num_empleado