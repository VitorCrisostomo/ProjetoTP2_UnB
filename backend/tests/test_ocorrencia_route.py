"""Testes de registro e consulta de ocorrências."""

from flask.testing import FlaskClient


def test_registrar_ocorrencia_sem_login_retorna_401(
    client: FlaskClient,
) -> None:
    """HU05: somente contas autenticadas registram ocorrências."""
    resposta = client.post("/ocorrencias", json={})

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}
