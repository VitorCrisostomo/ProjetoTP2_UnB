"""Testes da caixa de notificações (HU10 e HU16)."""

from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db


def test_consultar_notificacoes_sem_login_retorna_401(client: FlaskClient) -> None:
    """Caixa C1: usuário não autenticado não lê notificações."""
    resposta = client.get("/notificacoes")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_consultar_notificacoes_sem_notificacoes_retorna_lista_vazia(
    usuario: FlaskClient,
) -> None:
    """Caixa C2: quem não recebeu nada vê uma lista vazia."""
    resposta = usuario.get("/notificacoes")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_editar_ocorrencia_notifica_quem_a_acompanha(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
) -> None:
    """HU16 C16: seguidores são avisados quando a ocorrência é editada."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    edicao = usuario.put(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"tipo_id": tipo_buraco, "descricao": "Buraco aumentou"},
    )
    assert edicao.status_code == 200

    resposta = outro_usuario.get("/notificacoes")

    assert resposta.status_code == 200
    notificacoes = resposta.get_json()
    assert len(notificacoes) == 1
    assert set(notificacoes[0]) == {
        "id",
        "tipo",
        "ocorrencia_id",
        "mensagem",
        "criada_em",
    }
    assert notificacoes[0]["tipo"] == "acompanhamento"
    assert notificacoes[0]["ocorrencia_id"] == ocorrencia_do_usuario
    assert notificacoes[0]["mensagem"] == (
        f"A ocorrência {ocorrencia_do_usuario} que você acompanha foi alterada."
    )


def test_editar_ocorrencia_nao_notifica_quem_nao_a_acompanha(
    client: FlaskClient,
    conta_logada: dict[str, str],
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
) -> None:
    """HU16 C17: nem o autor nem quem não acompanha recebem o aviso."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    edicao = usuario.put(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"tipo_id": tipo_buraco, "descricao": "Buraco aumentou"},
    )
    assert edicao.status_code == 200

    assert usuario.get("/notificacoes").get_json() == []
    assert client.get("/notificacoes").get_json() == []


def test_consultar_notificacoes_ordena_da_mais_recente_para_antiga(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
) -> None:
    """Caixa C3: a notificação mais nova aparece primeiro."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    for descricao in ("Primeira edição", "Segunda edição"):
        edicao = usuario.put(
            f"/ocorrencias/{ocorrencia_do_usuario}",
            json={"tipo_id": tipo_buraco, "descricao": descricao},
        )
        assert edicao.status_code == 200

    notificacoes = outro_usuario.get("/notificacoes").get_json()

    assert [item["id"] for item in notificacoes] == [2, 1]


def test_edicao_invalida_nao_notifica_quem_acompanha(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
) -> None:
    """HU16 C18: só vale aviso quando a alteração de fato aconteceu."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    edicao = usuario.put(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"tipo_id": tipo_buraco, "descricao": "   "},
    )
    assert edicao.status_code == 400

    assert outro_usuario.get("/notificacoes").get_json() == []


def test_excluir_ocorrencia_notifica_quem_a_acompanha(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C19: o aviso de exclusão sobrevive à ocorrência."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    exclusao = usuario.delete(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"confirmar": True},
    )
    assert exclusao.status_code == 200

    notificacoes = outro_usuario.get("/notificacoes").get_json()

    assert [item["mensagem"] for item in notificacoes] == [
        f"A ocorrência {ocorrencia_do_usuario} que você acompanha foi excluída."
    ]
    assert notificacoes[0]["ocorrencia_id"] == ocorrencia_do_usuario


def test_excluir_ocorrencia_remove_os_acompanhamentos_dela(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C20: sem ocorrência, não há o que acompanhar."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    exclusao = usuario.delete(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"confirmar": True},
    )
    assert exclusao.status_code == 200

    assert outro_usuario.get("/acompanhamentos").get_json() == []
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM acompanhamentos").fetchone()[0]
    assert total == 0


def test_exclusao_sem_confirmacao_nao_notifica_quem_acompanha(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C21: a ocorrência continua existindo, então ninguém é avisado."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    exclusao = usuario.delete(f"/ocorrencias/{ocorrencia_do_usuario}")
    assert exclusao.status_code == 400

    assert outro_usuario.get("/notificacoes").get_json() == []
    assert len(outro_usuario.get("/acompanhamentos").get_json()) == 1


def test_exclusao_pelo_administrador_notifica_quem_acompanha(
    administrador: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU13 × HU16: quem exclui não muda o aviso aos seguidores."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    exclusao = administrador.delete(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"confirmar": True},
    )
    assert exclusao.status_code == 200

    notificacoes = outro_usuario.get("/notificacoes").get_json()

    assert [item["mensagem"] for item in notificacoes] == [
        f"A ocorrência {ocorrencia_do_usuario} que você acompanha foi excluída."
    ]


def test_excluir_conta_remove_as_notificacoes_dela(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
) -> None:
    """HU03 × caixa: a caixa pertence à conta e some com ela."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201
    edicao = usuario.put(
        f"/ocorrencias/{ocorrencia_do_usuario}",
        json={"tipo_id": tipo_buraco, "descricao": "Buraco aumentou"},
    )
    assert edicao.status_code == 200
    assert len(outro_usuario.get("/notificacoes").get_json()) == 1

    exclusao = outro_usuario.delete("/conta", json={"confirmar": True})

    assert exclusao.status_code == 204
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM notificacoes").fetchone()[0]
    assert total == 0
