"""Testes das preferências de notificação (HU10)."""

from flask.testing import FlaskClient


def test_definir_preferencia_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU10 C1: usuário não autenticado não define preferências."""
    resposta = client.put("/notificacoes/preferencias", json={})

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_definir_preferencia_sem_tipos_retorna_400(usuario: FlaskClient) -> None:
    """HU10 C2: é obrigatório escolher ao menos um tipo."""
    resposta = usuario.put("/notificacoes/preferencias", json={"regiao_id": 1})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipos inválidos."}
