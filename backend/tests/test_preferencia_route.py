"""Testes das preferências de notificação (HU10)."""

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db


def test_definir_preferencia_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU10 C1: usuário não autenticado não define preferências."""
    resposta = client.put("/notificacoes/preferencias", json={})

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_definir_preferencia_sem_tipos_retorna_400(usuario: FlaskClient) -> None:
    """HU10 C2: é obrigatório escolher ao menos um tipo."""
    resposta = usuario.put("/notificacoes/preferencias", json={"regiao_id": 1})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipos inválidos."}


@pytest.mark.parametrize("tipos", [[], "1", 1, None])
def test_definir_preferencia_com_tipos_invalidos_retorna_400(
    usuario: FlaskClient,
    tipos: object,
) -> None:
    """HU10 C3: `tipos_ids` precisa ser uma lista não vazia."""
    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": tipos, "regiao_id": 1},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipos inválidos."}


def test_definir_preferencia_com_tipo_inexistente_retorna_400(
    usuario: FlaskClient,
) -> None:
    """HU10 C4: cada tipo escolhido precisa existir."""
    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": [9999], "regiao_id": 1},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


def test_definir_preferencia_com_tipo_desativado_retorna_400(
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU10 C5: tipos desativados não podem ser escolhidos."""
    desativacao = administrador.post(f"/tipos/{tipo_buraco}/desativar")
    assert desativacao.status_code == 200

    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": [tipo_buraco], "regiao_id": 1},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


def test_definir_preferencia_sem_regiao_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU10 C6: a região de interesse é obrigatória."""
    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": [tipo_buraco]},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Região inválida."}


def test_definir_preferencia_com_regiao_inexistente_retorna_400(
    usuario: FlaskClient,
    tipo_buraco: int,
) -> None:
    """HU10 C7: a região precisa estar entre as regiões cadastradas."""
    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": [tipo_buraco], "regiao_id": 9999},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Região inválida."}


def test_definir_preferencia_valida_retorna_200_e_persiste(
    app: Flask,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C8: tipos e região válidos são gravados."""
    conta_id = usuario.get("/conta").get_json()["id"]

    resposta = usuario.put(
        "/notificacoes/preferencias",
        json={"tipos_ids": [tipo_buraco], "regiao_id": regiao_df},
    )

    assert resposta.status_code == 200
    assert resposta.get_json() == {"tipos_ids": [tipo_buraco], "regiao_id": regiao_df}
    with app.app_context():
        linha = (
            get_db()
            .execute(
                "SELECT regiao_id FROM preferencias_notificacao WHERE conta_id = ?",
                (conta_id,),
            )
            .fetchone()
        )
    assert linha is not None
    assert linha["regiao_id"] == regiao_df


def test_consultar_preferencia_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU10 C9: usuário não autenticado não consulta preferências."""
    resposta = client.get("/notificacoes/preferencias")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_consultar_preferencia_inexistente_retorna_404(usuario: FlaskClient) -> None:
    """HU10 C10: quem nunca definiu preferências recebe 404."""
    resposta = usuario.get("/notificacoes/preferencias")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Preferências não cadastradas."}


def test_consultar_preferencia_devolve_a_preferencia_salva(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C11: a consulta devolve o que foi definido."""
    dados = {"tipos_ids": [tipo_buraco], "regiao_id": regiao_df}
    assert usuario.put("/notificacoes/preferencias", json=dados).status_code == 200

    resposta = usuario.get("/notificacoes/preferencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == dados


def test_definir_preferencia_de_novo_substitui_a_anterior(
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C12: o usuário altera suas preferências com um novo `PUT`."""
    cadastro = administrador.post("/tipos", json={"nome": "Alagamento"})
    assert cadastro.status_code == 201
    tipo_alagamento = cadastro.get_json()["id"]
    primeira = {"tipos_ids": [tipo_buraco], "regiao_id": regiao_df}
    segunda = {"tipos_ids": [tipo_alagamento], "regiao_id": regiao_df}
    assert usuario.put("/notificacoes/preferencias", json=primeira).status_code == 200

    resposta = usuario.put("/notificacoes/preferencias", json=segunda)

    assert resposta.status_code == 200
    assert usuario.get("/notificacoes/preferencias").get_json() == segunda


def test_cancelar_preferencia_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU10 C13: usuário não autenticado não cancela preferências."""
    resposta = client.delete("/notificacoes/preferencias")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_cancelar_preferencia_inexistente_retorna_404(usuario: FlaskClient) -> None:
    """HU10 C14: não há o que cancelar."""
    resposta = usuario.delete("/notificacoes/preferencias")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Preferências não cadastradas."}


def test_cancelar_preferencia_retorna_200_e_remove_a_preferencia(
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C15: depois de cancelar, a conta fica sem preferências."""
    dados = {"tipos_ids": [tipo_buraco], "regiao_id": regiao_df}
    assert usuario.put("/notificacoes/preferencias", json=dados).status_code == 200

    resposta = usuario.delete("/notificacoes/preferencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Preferências canceladas com sucesso."}
    assert usuario.get("/notificacoes/preferencias").status_code == 404


def test_excluir_conta_remove_a_preferencia_dela(
    app: Flask,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU03 × HU10: a preferência pertence à conta e some com ela."""
    dados = {"tipos_ids": [tipo_buraco], "regiao_id": regiao_df}
    salvar = outro_usuario.put("/notificacoes/preferencias", json=dados)
    assert salvar.status_code == 200

    exclusao = outro_usuario.delete("/conta", json={"confirmar": True})

    assert exclusao.status_code == 204
    with app.app_context():
        consulta = "SELECT COUNT(*) FROM preferencias_notificacao"
        total = get_db().execute(consulta).fetchone()[0]
    assert total == 0
