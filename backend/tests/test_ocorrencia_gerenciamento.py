"""Testes de gerenciamento de ocorrências."""

import pytest
from flask.testing import FlaskClient


@pytest.fixture
def ocorrencia_criada(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> int:
    """Cria uma ocorrência pertencente ao usuário comum."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 201

    return int(resposta.get_json()["id"])


def test_editar_ocorrencia_sem_login_retorna_401(
    client: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: somente usuários autenticados editam ocorrências."""

    resposta = client.put(
        f"/ocorrencias/{ocorrencia_criada}",
        json={},
    )

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}
