"""Testes de listagem e filtragem de ocorrências."""

from flask.testing import FlaskClient


def test_listar_ocorrencias_sem_registros_retorna_lista_vazia(
    client: FlaskClient,
) -> None:
    """HU07: permite consultar ocorrências sem autenticação."""

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == []
