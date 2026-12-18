"""Pruebas unitarias del dominio (RF-03, RNF-02)."""
import pytest

from app.domain.models import Estado, Impacto, Prioridad, Servicio, calcular_huella, transicion_valida
from app.domain.priority import asignar_prioridad


def test_critica_servicio_esencial_impacto_alto_masivo():
    assert asignar_prioridad(Servicio.HISTORIA_CLINICA, Impacto.ALTO, 100) is Prioridad.CRITICA


def test_limite_99_personas_no_es_critica():  # condición límite
    assert asignar_prioridad(Servicio.HISTORIA_CLINICA, Impacto.ALTO, 99) is Prioridad.ALTA


@pytest.mark.parametrize("servicio,impacto,n,esperado", [
    (Servicio.CORREO, Impacto.ALTO, 500, Prioridad.ALTA),
    (Servicio.CORREO, Impacto.MEDIO, 10, Prioridad.MEDIA),
    (Servicio.CORREO, Impacto.BAJO, 50, Prioridad.MEDIA),
    (Servicio.CORREO, Impacto.BAJO, 49, Prioridad.BAJA),
])
def test_tabla_de_prioridades(servicio, impacto, n, esperado):
    assert asignar_prioridad(servicio, impacto, n) is esperado


def test_personas_negativas_es_entrada_invalida():  # entrada inválida
    with pytest.raises(ValueError):
        asignar_prioridad(Servicio.OTRO, Impacto.BAJO, -1)


def test_huella_ignora_mayusculas_y_espacios():
    a = calcular_huella("Hospital  Norte", Servicio.CORREO, "Falla  total")
    b = calcular_huella(" hospital norte ", Servicio.CORREO, "falla total")
    assert a == b


def test_transiciones_de_estado():
    assert transicion_valida(Estado.REGISTRADO, Estado.EN_ATENCION)
    assert not transicion_valida(Estado.CERRADO, Estado.EN_ATENCION)
