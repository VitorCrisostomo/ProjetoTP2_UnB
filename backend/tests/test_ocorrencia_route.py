"""Testes de registro e consulta de ocorrências."""

from datetime import datetime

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


def test_registrar_ocorrencia_com_tipo_desativado_retorna_400(
    usuario: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU05: não permite registrar ocorrências de tipos desativados."""

    cadastro = administrador.post(
        "/tipos",
        json={"nome": "Buraco"},
    )

    assert cadastro.status_code == 201

    tipo_id = cadastro.get_json()["id"]

    desativacao = administrador.post(
        f"/tipos/{tipo_id}/desativar",
    )

    assert desativacao.status_code == 200

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_id,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


def test_registrar_ocorrencia_com_descricao_vazia_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU05: a descrição da ocorrência é obrigatória."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "   ",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Descrição inválida."}


def test_registrar_ocorrencia_sem_localizacao_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU05: exige a localização da ocorrência."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Localização não obtida."}


def test_registrar_ocorrencia_sem_regiao_cadastrada_retorna_422(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU18: exige pelo menos uma região permitida."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert resposta.status_code == 422
    assert resposta.get_json() == {"erro": "Nenhuma região permitida cadastrada."}


def test_registrar_ocorrencia_fora_da_regiao_retorna_422(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU18: impede registros fora das regiões permitidas."""

    resposta = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": 0.0,
            "longitude": 0.0,
        },
    )

    assert resposta.status_code == 422
    assert resposta.get_json() == {"erro": "Localização não permitida."}


def test_registrar_ocorrencia_valida_retorna_201(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU05: registra uma ocorrência válida."""

    autor_id = usuario.get("/conta").get_json()["id"]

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

    dados = resposta.get_json()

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
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert cadastro.status_code == 201

    criada = cadastro.get_json()
    ocorrencia_id = criada["id"]

    resposta = client.get(f"/ocorrencias/{ocorrencia_id}")

    assert resposta.status_code == 200
    assert resposta.get_json() == criada


def test_consultar_ocorrencia_inexistente_retorna_404(
    client: FlaskClient,
) -> None:
    """HU07: informa quando uma ocorrência não existe."""

    resposta = client.get("/ocorrencias/9999")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_excluir_conta_do_autor_mantem_a_ocorrencia(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """Preserva a ocorrência após excluir a conta do autor."""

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

    criada = cadastro.get_json()

    exclusao = usuario.delete(
        "/conta",
        json={"confirmar": True},
    )

    assert exclusao.status_code in (200, 204)
    assert usuario.get("/conta").status_code == 401

    resposta = client.get(f"/ocorrencias/{criada['id']}")

    assert resposta.status_code == 200
    assert resposta.get_json() == criada
