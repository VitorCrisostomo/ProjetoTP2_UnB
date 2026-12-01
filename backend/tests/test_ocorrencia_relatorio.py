"""Testes de relatórios administrativos."""

from datetime import UTC, datetime

from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db
from app.estatistica.estatistica_repository import inserir_atividade


def test_relatorio_sem_autenticacao_retorna_401(
    client: FlaskClient,
) -> None:
    """HU17: exige autenticação para consultar relatórios."""

    resposta = client.get("/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_relatorio_solicitado_por_usuario_retorna_403(
    usuario: FlaskClient,
) -> None:
    """HU17: restringe relatórios aos administradores."""

    resposta = usuario.get("/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31")

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Sem permissão."}


def test_relatorio_sem_periodo_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: exige a seleção do período do relatório."""

    resposta = administrador.get("/ocorrencias/relatorio")

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Período obrigatório."}


def test_relatorio_com_data_invalida_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: rejeita datas inválidas no período selecionado."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-02-30&fim=2026-12-31"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Data inválida."}


def test_relatorio_com_periodo_invertido_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: impede a seleção de um período invertido."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-12-31&fim=2026-01-01"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Período inválido."}


def test_relatorio_de_periodo_sem_registros(
    administrador: FlaskClient,
) -> None:
    """HU17: apresenta um relatório de período sem atividades."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2000-01-01&fim=2000-12-31"
    )

    assert resposta.status_code == 200

    assert resposta.get_json() == {
        "inicio": "2000-01-01",
        "fim": "2000-12-31",
        "total_ocorrencias": 0,
        "total_usuarios": 0,
        "total_pesquisas": 0,
        "por_tipo": [],
        "por_regiao": [],
    }


def test_relatorio_contabiliza_ocorrencias_do_periodo(
    app: Flask,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU17: contabiliza somente ocorrências do período."""

    datas = (
        "2026-01-01T00:00:00+00:00",
        "2026-12-31T23:59:59+00:00",
        "2025-12-31T23:59:59+00:00",
        "2027-01-01T00:00:00+00:00",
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

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31"
    )

    assert resposta.status_code == 200
    assert resposta.get_json()["total_ocorrencias"] == 2


def test_relatorio_apresenta_distribuicao_por_tipo(
    app: Flask,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU17: apresenta a distribuição por tipo no período."""

    cadastro_tipo = administrador.post(
        "/tipos",
        json={"nome": "Alagamento"},
    )

    assert cadastro_tipo.status_code == 201

    tipo_alagamento = cadastro_tipo.get_json()["id"]

    registros: list[tuple[str, int]] = []

    for tipo_id, data in (
        (tipo_buraco, "2026-01-10T10:00:00+00:00"),
        (tipo_buraco, "2026-02-10T10:00:00+00:00"),
        (tipo_alagamento, "2026-03-10T10:00:00+00:00"),
        (tipo_alagamento, "2025-03-10T10:00:00+00:00"),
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

        registros.append((data, int(cadastro.get_json()["id"])))

    with app.app_context():
        conexao = get_db()

        conexao.executemany(
            "UPDATE ocorrencias SET criada_em = ? WHERE id = ?",
            registros,
        )

        conexao.commit()

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31"
    )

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


def test_relatorio_apresenta_distribuicao_por_regiao(
    app: Flask,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU17: apresenta a distribuição geográfica no período."""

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

    outra_regiao_id = outra_regiao.get_json()["id"]

    registros: list[tuple[str, int]] = []

    for latitude, longitude, data in (
        (-15.79, -47.88, "2026-01-10T10:00:00+00:00"),
        (-15.80, -47.89, "2026-02-10T10:00:00+00:00"),
        (-14.70, -47.00, "2026-03-10T10:00:00+00:00"),
        (-14.70, -47.00, "2025-03-10T10:00:00+00:00"),
    ):
        cadastro = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_buraco,
                "descricao": "Ocorrência registrada",
                "latitude": latitude,
                "longitude": longitude,
            },
        )

        assert cadastro.status_code == 201

        registros.append((data, int(cadastro.get_json()["id"])))

    with app.app_context():
        conexao = get_db()

        conexao.executemany(
            "UPDATE ocorrencias SET criada_em = ? WHERE id = ?",
            registros,
        )

        conexao.commit()

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31"
    )

    assert resposta.status_code == 200

    assert resposta.get_json()["por_regiao"] == [
        {
            "regiao_id": regiao_df,
            "regiao": "Plano Piloto",
            "total": 2,
        },
        {
            "regiao_id": outra_regiao_id,
            "regiao": "Outra região",
            "total": 1,
        },
    ]


def test_relatorio_contabiliza_pesquisas_realizadas(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU17: contabiliza pesquisas realizadas no período."""

    inicio = datetime.now(UTC).date().isoformat()

    assert client.get("/ocorrencias").status_code == 200

    assert usuario.get("/ocorrencias?tipo_id=1").status_code == 200

    assert client.get("/ocorrencias?tipo_id=abc").status_code == 400

    fim = datetime.now(UTC).date().isoformat()

    resposta = administrador.get(f"/ocorrencias/relatorio?inicio={inicio}&fim={fim}")

    assert resposta.status_code == 200
    assert resposta.get_json()["total_pesquisas"] == 2

    antigo = administrador.get(
        "/ocorrencias/relatorio?inicio=2000-01-01&fim=2000-12-31"
    )

    assert antigo.status_code == 200
    assert antigo.get_json()["total_pesquisas"] == 0


def test_relatorio_contabiliza_usuarios_ativos_sem_duplicacao(
    app: Flask,
    client: FlaskClient,
    conta_logada: dict[str, str],
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU17: contabiliza usuários distintos que utilizaram o sistema."""

    with app.app_context():
        conexao = get_db()
        conexao.execute("DELETE FROM atividades")
        conexao.commit()

    inicio = datetime.now(UTC).date().isoformat()

    assert usuario.get("/conta").status_code == 200
    assert usuario.get("/conta").status_code == 200

    assert client.get("/conta").status_code == 200

    anonimo = app.test_client()

    assert anonimo.get("/ocorrencias").status_code == 200

    fim = datetime.now(UTC).date().isoformat()

    resposta = administrador.get(f"/ocorrencias/relatorio?inicio={inicio}&fim={fim}")

    assert resposta.status_code == 200
    assert resposta.get_json()["total_usuarios"] == 2


def test_relatorio_considera_usuarios_ativos_apenas_no_periodo(
    app: Flask,
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU17: contabiliza usuários ativos somente no período."""

    usuario_id = usuario.get("/conta").get_json()["id"]

    administrador_id = administrador.get("/conta").get_json()["id"]

    with app.app_context():
        conexao = get_db()

        inserir_atividade(
            conexao,
            usuario_id,
            "acesso",
            "2020-06-10T10:00:00+00:00",
        )

        inserir_atividade(
            conexao,
            administrador_id,
            "acesso",
            "2019-06-10T10:00:00+00:00",
        )

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2020-01-01&fim=2020-12-31"
    )

    assert resposta.status_code == 200
    assert resposta.get_json()["total_usuarios"] == 1
