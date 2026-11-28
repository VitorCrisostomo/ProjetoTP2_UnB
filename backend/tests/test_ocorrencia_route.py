"""Testes dos endpoints de ocorrências (HU05)."""

from flask.testing import FlaskClient


def _corpo_valido(
    tipo_id: int,
    **alteracoes: object,
) -> dict[str, object]:
    """Monta o corpo de uma requisição de criação válida."""
    corpo: dict[str, object] = {
        "tipo_id": tipo_id,
        "descricao": "Buraco grande na via",
        "latitude": -15.79,
        "longitude": -47.88,
    }

    corpo.update(alteracoes)

    return corpo


def test_registrar_ocorrencia_sem_login_retorna_401(
    client: FlaskClient,
) -> None:
    """HU05 C1: usuário não autenticado não registra ocorrências."""
    response = client.post("/ocorrencias", json={})

    assert response.status_code == 401
    assert response.get_json() == {"erro": "Não autenticado."}


def test_registrar_ocorrencia_com_conta_restrita_retorna_403(
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU05 C2 e HU14: conta restrita não cria ocorrências."""
    id_usuario = usuario.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{id_usuario}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    response = usuario.post("/ocorrencias", json={})

    assert response.status_code == 403
    assert response.get_json() == {"erro": "Conta restrita."}


def test_registrar_ocorrencia_com_tipo_inexistente_retorna_400(
    usuario: FlaskClient,
) -> None:
    """HU05 C3: o tipo precisa existir."""
    response = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(9999),
    )

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Tipo inválido."}


def test_registrar_ocorrencia_sem_tipo_retorna_400(
    usuario: FlaskClient,
) -> None:
    """HU05 C3: o tipo precisa ser selecionado."""
    corpo = _corpo_valido(1)
    del corpo["tipo_id"]

    response = usuario.post("/ocorrencias", json=corpo)

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Tipo inválido."}


def test_registrar_ocorrencia_com_tipo_desativado_retorna_400(
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU05 C3: tipos desativados não aceitam novos registros."""
    cadastro = administrador.post(
        "/tipos",
        json={"nome": "Obsoleto"},
    )

    assert cadastro.status_code == 201

    tipo_id = cadastro.get_json()["id"]

    desativacao = administrador.post(
        f"/tipos/{tipo_id}/desativar",
    )

    assert desativacao.status_code == 200

    response = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(tipo_id),
    )

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Tipo inválido."}
