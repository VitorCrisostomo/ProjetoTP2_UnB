"""Testes de relatórios administrativos."""

from flask.testing import FlaskClient


def test_relatorio_sem_autenticacao_retorna_401(
    client: FlaskClient,
) -> None:
    """HU17: exige autenticação para consultar relatórios."""

    resposta = client.get("/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}
