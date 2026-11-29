"""Testes da caixa de notificações (HU10 e HU16)."""

from flask.testing import FlaskClient


def test_consultar_notificacoes_sem_login_retorna_401(client: FlaskClient) -> None:
    """Caixa C1: usuário não autenticado não lê notificações."""
    resposta = client.get("/notificacoes")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_consultar_notificacoes_sem_notificacoes_retorna_lista_vazia(
    usuario: FlaskClient,
) -> None:
    """Caixa C2: quem não recebeu nada vê uma lista vazia."""
    resposta = usuario.get("/notificacoes")

    assert resposta.status_code == 200
    assert resposta.get_json() == []
