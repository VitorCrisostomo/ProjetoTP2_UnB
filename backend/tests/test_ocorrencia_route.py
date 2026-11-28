"""Testes de registro e consulta de ocorrências."""

from flask.testing import FlaskClient


def test_registrar_ocorrencia_sem_login_retorna_401(
    client: FlaskClient,
) -> None:
    """HU05: somente contas autenticadas registram ocorrências."""
    resposta = client.post("/ocorrencias", json={})

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_registrar_ocorrencia_com_conta_restrita_retorna_403(
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU14: contas restritas não podem registrar ocorrências."""

    autor_id = usuario.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{autor_id}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    resposta = usuario.post("/ocorrencias", json={})

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Conta restrita."}


def test_registrar_ocorrencia_com_tipo_inexistente_retorna_400(
    usuario: FlaskClient,
) -> None:
    """HU05: exige um tipo de ocorrência existente."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": 9999,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


def test_registrar_ocorrencia_sem_tipo_retorna_400(
    usuario: FlaskClient,
) -> None:
    """HU05: o tipo da ocorrência é obrigatório."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}
