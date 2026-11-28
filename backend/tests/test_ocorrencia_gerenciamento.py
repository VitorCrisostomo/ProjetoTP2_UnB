"""Testes de gerenciamento de ocorrências (HU06 e HU13)."""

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


def test_editar_ocorrencia_de_outro_usuario_retorna_403(
    client: FlaskClient,
    conta_logada: dict[str, str],
    ocorrencia_criada: int,
    tipo_buraco: int,
) -> None:
    """HU06: somente o autor pode editar sua ocorrência."""
    resposta = client.put(
        f"/ocorrencias/{ocorrencia_criada}",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Alteração indevida",
        },
    )

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Sem permissão."}


def test_editar_ocorrencia_com_conta_restrita_retorna_403(
    usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_criada: int,
    tipo_buraco: int,
) -> None:
    """HU14: uma conta restrita não pode editar ocorrências."""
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


@pytest.mark.parametrize(
    "alteracoes, mensagem",
    [
        ({"tipo_id": 9999}, "Tipo inválido."),
        ({"descricao": "   "}, "Descrição inválida."),
    ],
)
def test_editar_ocorrencia_com_dados_invalidos(
    usuario: FlaskClient,
    ocorrencia_criada: int,
    tipo_buraco: int,
    alteracoes: dict[str, object],
    mensagem: str,
) -> None:
    """HU06: dados inválidos não modificam a ocorrência."""
    url = f"/ocorrencias/{ocorrencia_criada}"

    dados_anteriores = usuario.get(url).get_json()

    dados: dict[str, object] = {
        "tipo_id": tipo_buraco,
        "descricao": "Nova descrição",
    }

    dados.update(alteracoes)

    resposta = usuario.put(url, json=dados)

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": mensagem}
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

    resposta = usuario.put(
        f"/ocorrencias/{ocorrencia_criada}",
        json={
            "tipo_id": tipo_id,
            "descricao": "Nova descrição",
        },
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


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
