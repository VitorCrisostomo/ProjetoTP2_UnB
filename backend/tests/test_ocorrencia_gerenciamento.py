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


def test_editar_ocorrencia_com_conta_restrita_retorna_403(
    usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_criada: int,
    tipo_buraco: int,
) -> None:
    """HU14: contas restritas não podem editar ocorrências."""

    autor_id = usuario.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{autor_id}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    resposta = usuario.put(
        f"/ocorrencias/{ocorrencia_criada}",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Nova descrição",
        },
    )

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Conta restrita."}


def test_editar_ocorrencia_inexistente_retorna_404(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU06: informa quando a ocorrência não existe."""

    resposta = usuario.put(
        "/ocorrencias/9999",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Nova descrição",
        },
    )

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_editar_ocorrencia_de_outro_usuario_retorna_403(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
    tipo_buraco: int,
) -> None:
    """HU06: somente o autor pode editar sua ocorrência."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = client.get(url).get_json()

    resposta = client.put(
        url,
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Alteração indevida",
        },
    )

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Sem permissão."}

    assert client.get(url).get_json() == dados_anteriores


def test_editar_ocorrencia_com_tipo_inexistente_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: exige um tipo existente durante a edição."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.put(
        url,
        json={
            "tipo_id": 9999,
            "descricao": "Nova descrição",
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}

    assert usuario.get(url).get_json() == dados_anteriores


def test_editar_ocorrencia_com_descricao_invalida_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
    tipo_buraco: int,
) -> None:
    """HU06: exige uma descrição válida durante a edição."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.put(
        url,
        json={
            "tipo_id": tipo_buraco,
            "descricao": "   ",
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Descrição inválida."}

    assert usuario.get(url).get_json() == dados_anteriores


def test_editar_ocorrencia_com_tipo_desativado(
    usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: não permite selecionar um tipo desativado."""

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

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.put(
        url,
        json={
            "tipo_id": tipo_id,
            "descricao": "Nova descrição",
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}
    assert usuario.get(url).get_json() == dados_anteriores


def test_editar_ocorrencia_valida_retorna_200(
    usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: modifica e persiste o tipo e a descrição."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    cadastro = administrador.post(
        "/tipos",
        json={"nome": "Alagamento"},
    )

    assert cadastro.status_code == 201

    novo_tipo = cadastro.get_json()["id"]

    resposta = usuario.put(
        url,
        json={
            "tipo_id": novo_tipo,
            "descricao": "Via completamente alagada",
        },
    )

    assert resposta.status_code == 200

    dados_esperados = {
        **dados_anteriores,
        "tipo_id": novo_tipo,
        "tipo": "Alagamento",
        "descricao": "Via completamente alagada",
    }

    assert resposta.get_json() == dados_esperados
    assert usuario.get(url).get_json() == dados_esperados


def test_excluir_ocorrencia_sem_login_retorna_401(
    client: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: exige autenticação para excluir ocorrências."""

    resposta = client.delete(
        f"/ocorrencias/{ocorrencia_criada}",
        json={"confirmar": True},
    )

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_excluir_ocorrencia_inexistente_retorna_404(
    usuario: FlaskClient,
) -> None:
    """HU06: impede a exclusão de uma ocorrência inexistente."""

    resposta = usuario.delete(
        "/ocorrencias/9999",
        json={"confirmar": True},
    )

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_excluir_ocorrencia_de_outro_usuario_retorna_403(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
) -> None:
    """HU06: impede a exclusão por outro usuário comum."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = client.get(url).get_json()

    resposta = client.delete(
        url,
        json={"confirmar": True},
    )

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Sem permissão."}

    consulta = client.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores


def test_excluir_ocorrencia_sem_confirmacao_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: exige confirmação explícita para excluir."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.delete(url, json={})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Confirmação obrigatória."}

    consulta = usuario.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores


def test_excluir_ocorrencia_com_confirmacao_falsa_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: impede a exclusão quando a confirmação é falsa."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.delete(
        url,
        json={"confirmar": False},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Confirmação obrigatória."}

    consulta = usuario.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores


def test_excluir_ocorrencia_com_confirmacao_textual_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: rejeita confirmação enviada como texto."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.delete(
        url,
        json={"confirmar": "true"},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Confirmação obrigatória."}

    consulta = usuario.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores


def test_excluir_ocorrencia_com_confirmacao_numerica_retorna_400(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: rejeita confirmação enviada como número."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    resposta = usuario.delete(
        url,
        json={"confirmar": 1},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Confirmação obrigatória."}

    consulta = usuario.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores


def test_excluir_ocorrencia_com_confirmacao_retorna_200(
    usuario: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU06: exclui definitivamente uma ocorrência confirmada."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    assert usuario.get(url).status_code == 200

    resposta = usuario.delete(
        url,
        json={"confirmar": True},
    )

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Ocorrência excluída com sucesso."}

    consulta = usuario.get(url)

    assert consulta.status_code == 404
    assert consulta.get_json() == {"erro": "Ocorrência inexistente."}


def test_autor_restrito_pode_excluir_ocorrencia(
    usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU14: permite que um autor restrito exclua sua ocorrência."""

    autor_id = usuario.get("/conta").get_json()["id"]

    restricao = administrador.put(
        f"/contas/{autor_id}/restricao",
        json={"restrita": True},
    )

    assert restricao.status_code == 200

    url = f"/ocorrencias/{ocorrencia_criada}"

    resposta = usuario.delete(
        url,
        json={"confirmar": True},
    )

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Ocorrência excluída com sucesso."}

    assert usuario.get(url).status_code == 404


def test_administrador_pode_excluir_ocorrencia_de_outro_usuario(
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU13: permite ao administrador excluir ocorrências de terceiros."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    assert administrador.get(url).status_code == 200

    resposta = administrador.delete(
        url,
        json={"confirmar": True},
    )

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Ocorrência excluída com sucesso."}

    assert administrador.get(url).status_code == 404


def test_administrador_nao_pode_excluir_sem_confirmacao(
    administrador: FlaskClient,
    ocorrencia_criada: int,
) -> None:
    """HU13: exige confirmação mesmo para administradores."""

    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = administrador.get(url).get_json()

    resposta = administrador.delete(
        url,
        json={},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Confirmação obrigatória."}

    consulta = administrador.get(url)

    assert consulta.status_code == 200
    assert consulta.get_json() == dados_anteriores
