"""Testes do modelo Regiao."""

from app.regiao.regiao_model import Regiao


def test_regiao_contem_respeita_os_limites_inclusivos() -> None:
    """HU18: os limites do retângulo pertencem à região."""
    regiao = Regiao(1, "Teste", -16.0, -15.0, -48.0, -47.0)

    assert regiao.contem(-15.5, -47.5)
    assert regiao.contem(-16.0, -48.0)
    assert regiao.contem(-15.0, -47.0)
    assert not regiao.contem(-14.9, -47.5)
    assert not regiao.contem(-15.5, -46.9)
