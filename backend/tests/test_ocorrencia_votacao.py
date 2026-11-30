import pytest
from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db


@pytest.fixture
def ocorrencia_criada(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> int:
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


def test_votar_sem_login_retorna_401(
    client: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    resposta = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_conta_restrita_nao_pode_votar(
    client: FlaskClient,
    conta_logada: dict[str, str],
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    conta_id = client.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{conta_id}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    resposta = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Conta restrita."}


def test_votar_em_ocorrencia_inexistente(
    client: FlaskClient,
    conta_logada: dict[str, str],
) -> None:
    resposta = client.post("/ocorrencias/999/votos")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_autor_nao_pode_votar_na_propria_ocorrencia(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    resposta = usuario.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 403
    assert resposta.get_json() == {
        "erro": "Não é permitido votar na própria ocorrência."
    }


def test_usuario_pode_votar_em_ocorrencia(
    app: Flask,
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    conta_id = client.get("/conta").get_json()["id"]

    resposta = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 201
    assert resposta.get_json() == {"mensagem": "Voto registrado com sucesso."}

    with app.app_context():
        voto = (
            get_db()
            .execute(
                """
            SELECT ocorrencia_id, conta_id
            FROM votos
            WHERE ocorrencia_id = ? AND conta_id = ?
            """,
                (ocorrencia_criada, conta_id),
            )
            .fetchone()
        )

        assert voto is not None


def test_usuario_nao_pode_votar_duas_vezes(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    primeira_resposta = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert primeira_resposta.status_code == 201

    segunda_resposta = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert segunda_resposta.status_code == 409
    assert segunda_resposta.get_json() == {"erro": "Voto já registrado."}


def test_ocorrencia_exibe_total_de_votos(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    caminho = f"/ocorrencias/{ocorrencia_criada}"

    antes = client.get(caminho)

    assert antes.status_code == 200
    assert antes.get_json()["total_votos"] == 0

    voto = client.post(f"{caminho}/votos")

    assert voto.status_code == 201

    depois = client.get(caminho)

    assert depois.status_code == 200
    assert depois.get_json()["total_votos"] == 1


def test_usuario_pode_retirar_voto(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    caminho = f"/ocorrencias/{ocorrencia_criada}"

    voto = client.post(f"{caminho}/votos")

    assert voto.status_code == 201

    resposta = client.delete(f"{caminho}/votos")

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Voto removido com sucesso."}

    ocorrencia = client.get(caminho)

    assert ocorrencia.status_code == 200
    assert ocorrencia.get_json()["total_votos"] == 0


def test_retirar_voto_sem_login_retorna_401(
    client: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    resposta = client.delete(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_retirar_voto_inexistente_retorna_404(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    resposta = client.delete(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Voto não encontrado."}


def test_listagem_exibe_total_de_votos(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    voto = client.post(f"/ocorrencias/{ocorrencia_criada}/votos")

    assert voto.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200

    ocorrencias = resposta.get_json()

    assert len(ocorrencias) == 1
    assert ocorrencias[0]["id"] == ocorrencia_criada
    assert ocorrencias[0]["total_votos"] == 1


def test_conta_restrita_pode_retirar_voto(
    client: FlaskClient,
    conta_logada: dict[str, str],
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    caminho = f"/ocorrencias/{ocorrencia_criada}"

    voto = client.post(f"{caminho}/votos")

    assert voto.status_code == 201

    conta_id = client.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{conta_id}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    resposta = client.delete(f"{caminho}/votos")

    assert resposta.status_code == 200

    ocorrencia = client.get(caminho)

    assert ocorrencia.status_code == 200
    assert ocorrencia.get_json()["total_votos"] == 0


def test_troca_voto_e_atualiza_estatisticas(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
    regiao_df: int,
) -> None:
    url = f"/ocorrencias/{ocorrencia_criada}/votos"
    assert client.post(url, json={"valor": True}).status_code == 400
    assert client.post(url, json={"valor": 1}).status_code == 201
    assert client.post(url, json={"valor": -1}).status_code == 201
    assert client.get(url).get_json() == {
        "upvotes": 0,
        "downvotes": 1,
        "meu_voto": -1,
        "pode_votar": True,
    }
    stats_url = f"/ocorrencias/estatisticas?regiao_id={regiao_df}"
    assert client.get(stats_url).get_json()["downvotes"] == 1
    assert client.delete(url).status_code == 200
    assert client.get(stats_url).get_json()["downvotes"] == 0
