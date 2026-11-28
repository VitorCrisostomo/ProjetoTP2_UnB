"""Testes dos endpoints de ocorrências (HU05)."""

from datetime import datetime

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


def test_registrar_ocorrencia_com_descricao_vazia_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU05 C4: a descrição é obrigatória."""
    corpo = _corpo_valido(
        tipo_buraco,
        descricao="   ",
    )

    response = usuario.post("/ocorrencias", json=corpo)

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Descrição inválida."}


def test_registrar_ocorrencia_sem_localizacao_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU05 C5: sem localização o registro não é concluído."""
    corpo = _corpo_valido(tipo_buraco)
    del corpo["latitude"]

    response = usuario.post("/ocorrencias", json=corpo)

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Localização não obtida."}


def test_registrar_ocorrencia_sem_regiao_cadastrada_retorna_422(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU18 C2: sem região permitida, nada é registrado."""
    response = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(tipo_buraco),
    )

    assert response.status_code == 422
    assert response.get_json() == {"erro": "Nenhuma região permitida cadastrada."}


def test_registrar_ocorrencia_fora_da_regiao_retorna_422(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU18 C3: fora das regiões permitidas, o registro é recusado."""
    corpo = _corpo_valido(
        tipo_buraco,
        latitude=0.0,
        longitude=0.0,
    )

    response = usuario.post("/ocorrencias", json=corpo)

    assert response.status_code == 422
    assert response.get_json() == {"erro": "Localização não permitida."}


def test_registrar_ocorrencia_valida_retorna_201(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU05: registra uma ocorrência válida."""
    autor_id = usuario.get("/conta").get_json()["id"]

    response = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(tipo_buraco),
    )

    assert response.status_code == 201

    dados = response.get_json()

    assert isinstance(dados["id"], int)
    assert dados["autor_id"] == autor_id
    assert dados["tipo_id"] == tipo_buraco
    assert dados["tipo"] == "Buraco"
    assert dados["descricao"] == "Buraco grande na via"
    assert dados["latitude"] == -15.79
    assert dados["longitude"] == -47.88

    data = datetime.fromisoformat(dados["criada_em"])

    assert data.tzinfo is not None


def test_consultar_ocorrencia_devolve_os_dados_sem_exigir_login(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU07: qualquer pessoa pode consultar uma ocorrência."""
    cadastro = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(tipo_buraco),
    )

    assert cadastro.status_code == 201

    criada = cadastro.get_json()
    ocorrencia_id = criada["id"]

    response = client.get(f"/ocorrencias/{ocorrencia_id}")

    assert response.status_code == 200
    assert response.get_json() == criada


def test_consultar_ocorrencia_inexistente_retorna_404(
    client: FlaskClient,
) -> None:
    """Informa quando uma ocorrência não existe."""
    response = client.get("/ocorrencias/9999")

    assert response.status_code == 404
    assert response.get_json() == {"erro": "Ocorrência inexistente."}


def test_excluir_conta_do_autor_mantem_a_ocorrencia(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """Preserva a ocorrência após excluir a conta do autor."""
    cadastro = usuario.post(
        "/ocorrencias",
        json=_corpo_valido(tipo_buraco),
    )

    assert cadastro.status_code == 201

    criada = cadastro.get_json()

    exclusao = usuario.delete(
        "/conta",
        json={"confirmar": True},
    )

    assert exclusao.status_code in (200, 204)
    assert usuario.get("/conta").status_code == 401

    response = client.get(f"/ocorrencias/{criada['id']}")

    assert response.status_code == 200
    assert response.get_json() == criada
