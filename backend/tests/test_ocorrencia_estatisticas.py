"""Testes de estatísticas de ocorrências por região."""

from flask.testing import FlaskClient


def test_estatisticas_de_regiao_sem_ocorrencias(
    client: FlaskClient,
    regiao_df: int,
) -> None:
    """HU11: apresenta estatísticas de uma região sem registros."""

    resposta = client.get(f"/ocorrencias/estatisticas?regiao_id={regiao_df}")

    assert resposta.status_code == 200

    assert resposta.get_json() == {
        "total": 0,
        "por_tipo": [],
        "evolucao": [],
    }


def test_estatisticas_sem_regiao_retorna_400(
    client: FlaskClient,
) -> None:
    """HU11: exige a seleção de uma região geográfica."""

    resposta = client.get("/ocorrencias/estatisticas")

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Região obrigatória."}


def test_estatisticas_com_regiao_invalida_retorna_400(
    client: FlaskClient,
) -> None:
    """HU11: rejeita identificadores de região inválidos."""

    resposta = client.get("/ocorrencias/estatisticas?regiao_id=abc")

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Região inválida."}


def test_estatisticas_de_regiao_inexistente_retorna_404(
    client: FlaskClient,
) -> None:
    """HU11: impede consultar estatísticas de uma região inexistente."""

    resposta = client.get("/ocorrencias/estatisticas?regiao_id=9999")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Região inexistente."}


def test_estatisticas_apresentam_total_de_ocorrencias(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU11: contabiliza as ocorrências da região."""

    for descricao in ("Primeiro buraco", "Segundo buraco"):
        cadastro = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_buraco,
                "descricao": descricao,
                "latitude": -15.79,
                "longitude": -47.88,
            },
        )

        assert cadastro.status_code == 201

    resposta = client.get(f"/ocorrencias/estatisticas?regiao_id={regiao_df}")

    assert resposta.status_code == 200
    assert resposta.get_json()["total"] == 2
