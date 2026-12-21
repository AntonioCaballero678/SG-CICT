import pytest

from src.equipment.equipment import EstadoInstrumento, Instrumento, Laboratorio

def test_flujo_averia_y_reparacion_instrumento():
    """Simula CU-05: disponible -> reparación -> revisión -> disponible."""
    inst = Instrumento("eq3", "Espectrómetro", "RMN 500MHz", True, 40.0)
    assert inst.estado == EstadoInstrumento.DISPONIBLE

    inst.cambiar_estado(EstadoInstrumento.EN_REPARACION)
    assert inst.estado == EstadoInstrumento.EN_REPARACION

    with pytest.raises(ValueError):
        inst.cambiar_estado(EstadoInstrumento.EN_CALIBRACION)

    inst.cambiar_estado(EstadoInstrumento.EN_REVISION)
    assert inst.estado == EstadoInstrumento.EN_REVISION

    inst.cambiar_estado(EstadoInstrumento.DISPONIBLE)
    assert inst.estado == EstadoInstrumento.DISPONIBLE


def test_calculo_facturacion_uso_instrumentos():
    """Simula CU-10: calcula el coste total según tarifa/hora y horas usadas."""
    micro = Instrumento("eq1", "Microscopio", "Electrónico", True, 50.0)
    centri = Instrumento("eq2", "Centrífuga", "10000 rpm", False, 15.0)
    lab = Laboratorio("lab1", "BioLab", "Edificio C", [micro, centri])

    horas_por_equipo = {"eq1": 3, "eq2": 2}
    total = sum(
        inst.tarifa_hora * horas_por_equipo[inst.id_instrumento]
        for inst in lab.listar_instrumentos()
        if inst.id_instrumento in horas_por_equipo
    )

    assert total == 180.0