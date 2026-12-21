import pytest

from src.equipment.equipment import EstadoInstrumento, Instrumento, Laboratorio
from src.users.users import Investigador, TipoInvestigador, Usuario


def test_login_y_logout_usuario():
    user = Usuario("u1", "Pepe Pepez", "pepe@uco.es", "secreta123", activo=True)

    assert user.iniciar_sesion("pepe@uco.es", "mal") is False
    assert user.sesion_iniciada is False

    assert user.iniciar_sesion("pepe@uco.es", "secreta123") is True
    assert user.sesion_iniciada is True

    user.cerrar_sesion()
    assert user.sesion_iniciada is False


def test_usuario_inactivo_no_puede_iniciar_sesion():
    externo = Investigador(
        id="i1",
        nombre_completo="Carlos Ruiz",
        correo_electronico="carlos@empresa.com",
        contrasena="pwd",
        tipo_investigador=TipoInvestigador.EXTERNO,
        nif_empresa="B12345678",
        activo=False,
    )

    assert externo.iniciar_sesion("carlos@empresa.com", "pwd") is False
    assert externo.tipo_investigador == "Externo"


def test_cambio_estado_instrumento_valido_e_invalido():
    inst = Instrumento("eq1", "Microscopio", "Óptico 4K", True, 25.0)

    inst.cambiar_estado("En_Calibracion")
    assert inst.estado == EstadoInstrumento.EN_CALIBRACION

    with pytest.raises(ValueError):
        inst.cambiar_estado(EstadoInstrumento.EN_REVISION)


def test_laboratorio_lista_instrumentos_sin_mutar_externa():
    inst = Instrumento("eq2", "Centrífuga", "10000 rpm", False, 15.0)
    lab = Laboratorio("lab1", "BioLab", "Edificio C", [inst])

    lista = lab.listar_instrumentos()
    lista.clear()

    assert len(lab.listar_instrumentos()) == 1