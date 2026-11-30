"""Testes de estatísticas de ocorrências por região."""

from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db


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
        "upvotes": 0,
        "downvotes": 0,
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


def test_estatisticas_consideram_apenas_regiao_selecionada(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU11: desconsidera ocorrências fora da região selecionada."""

    outra_regiao = administrador.post(
        "/regioes",
        json={
            "nome": "Outra região",
            "lat_min": -14.9,
            "lat_max": -14.4,
            "lon_min": -47.2,
            "lon_max": -46.7,
        },
    )

    assert outra_regiao.status_code == 201

    dentro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Ocorrência dentro da região",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert dentro.status_code == 201

    fora = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Ocorrência em outra região",
            "latitude": -14.7,
            "longitude": -47.0,
        },
    )

    assert fora.status_code == 201

    resposta = client.get(f"/ocorrencias/estatisticas?regiao_id={regiao_df}")

    assert resposta.status_code == 200
    assert resposta.get_json()["total"] == 1


def test_estatisticas_apresentam_distribuicao_por_tipo(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU11: apresenta a quantidade de ocorrências por tipo."""

    cadastro_tipo = administrador.post(
        "/tipos",
        json={"nome": "Alagamento"},
    )

    assert cadastro_tipo.status_code == 201

    tipo_alagamento = cadastro_tipo.get_json()["id"]

    for tipo_id in (
        tipo_buraco,
        tipo_buraco,
        tipo_alagamento,
    ):
        cadastro = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_id,
                "descricao": "Ocorrência registrada",
                "latitude": -15.79,
                "longitude": -47.88,
            },
        )

        assert cadastro.status_code == 201

    resposta = client.get(f"/ocorrencias/estatisticas?regiao_id={regiao_df}")

    assert resposta.status_code == 200

    assert resposta.get_json()["por_tipo"] == [
        {
            "tipo_id": tipo_buraco,
            "tipo": "Buraco",
            "total": 2,
        },
        {
            "tipo_id": tipo_alagamento,
            "tipo": "Alagamento",
            "total": 1,
        },
    ]


def test_estatisticas_apresentam_evolucao_mensal(
    app: Flask,
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU11: apresenta a evolução mensal das ocorrências."""

    datas = (
        "2026-02-10T10:00:00+00:00",
        "2026-01-15T10:00:00+00:00",
        "2026-02-20T10:00:00+00:00",
    )

    registros: list[tuple[str, int]] = []

    for data in datas:
        cadastro = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_buraco,
                "descricao": "Ocorrência registrada",
                "latitude": -15.79,
                "longitude": -47.88,
            },
        )

        assert cadastro.status_code == 201

        ocorrencia_id = int(cadastro.get_json()["id"])

        registros.append((data, ocorrencia_id))

    with app.app_context():
        conexao = get_db()

        conexao.executemany(
            "UPDATE ocorrencias SET criada_em = ? WHERE id = ?",
            registros,
        )

        conexao.commit()

    resposta = client.get(f"/ocorrencias/estatisticas?regiao_id={regiao_df}")

    assert resposta.status_code == 200

    assert resposta.get_json()["evolucao"] == [
        {"mes": "2026-01", "total": 1},
        {"mes": "2026-02", "total": 2},
    ]
