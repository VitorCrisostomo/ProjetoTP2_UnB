"""Testes de listagem e filtragem de ocorrências."""

from flask.testing import FlaskClient


def test_listar_ocorrencias_sem_registros_retorna_lista_vazia(
    client: FlaskClient,
) -> None:
    """HU07: permite consultar ocorrências sem autenticação."""

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_listar_ocorrencias_com_registros_retorna_dados(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU07: lista ocorrências cadastradas sem exigir login."""

    cadastro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert cadastro.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == [cadastro.get_json()]


def test_listar_ocorrencias_ordena_da_mais_recente_para_antiga(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """Verifica a ordenação das ocorrências por registro."""

    primeira = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Primeira ocorrência",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert primeira.status_code == 201

    segunda = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Segunda ocorrência",
            "latitude": -15.80,
            "longitude": -47.89,
        },
    )

    assert segunda.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200

    assert resposta.get_json() == [
        segunda.get_json(),
        primeira.get_json(),
    ]
