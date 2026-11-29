"""Testes dos endpoints de acompanhamento de ocorrências (HU16)."""

from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db


def test_acompanhar_ocorrencia_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU16 C1: usuário não autenticado não acompanha ocorrências."""
    resposta = client.post("/ocorrencias/1/acompanhamento")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_acompanhar_ocorrencia_inexistente_retorna_404(usuario: FlaskClient) -> None:
    """HU16 C2: a ocorrência acompanhada precisa existir."""
    resposta = usuario.post("/ocorrencias/999/acompanhamento")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_acompanhar_a_propria_ocorrencia_retorna_403(
    usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C3: o autor não acompanha a própria ocorrência."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"

    resposta = usuario.post(caminho)

    assert resposta.status_code == 403
    assert resposta.get_json() == {
        "erro": "Não é permitido acompanhar a própria ocorrência."
    }


def test_acompanhar_ocorrencia_de_outro_usuario_retorna_201(
    app: Flask,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C4: outro usuário passa a acompanhar a ocorrência."""
    conta_id = outro_usuario.get("/conta").get_json()["id"]

    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"

    resposta = outro_usuario.post(caminho)

    assert resposta.status_code == 201
    assert resposta.get_json() == {"mensagem": "Ocorrência acompanhada com sucesso."}
    with app.app_context():
        acompanhamento = (
            get_db()
            .execute(
                """
                SELECT 1 FROM acompanhamentos
                WHERE ocorrencia_id = ? AND conta_id = ?
                """,
                (ocorrencia_do_usuario, conta_id),
            )
            .fetchone()
        )
    assert acompanhamento is not None


def test_acompanhar_duas_vezes_retorna_409(
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C5: cada conta acompanha uma ocorrência no máximo uma vez."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    resposta = outro_usuario.post(caminho)

    assert resposta.status_code == 409
    assert resposta.get_json() == {"erro": "Ocorrência já acompanhada."}


def test_conta_restrita_pode_acompanhar_ocorrencia(
    outro_usuario: FlaskClient,
    administrador: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C6: a restrição da HU14 não impede o acompanhamento."""
    conta_id = outro_usuario.get("/conta").get_json()["id"]
    restricao = administrador.put(
        f"/contas/{conta_id}/restricao",
        json={"restrita": True},
    )
    assert restricao.status_code == 200

    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"

    resposta = outro_usuario.post(caminho)

    assert resposta.status_code == 201


def test_cancelar_acompanhamento_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU16 C7: usuário não autenticado não cancela acompanhamentos."""
    resposta = client.delete("/ocorrencias/1/acompanhamento")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_cancelar_acompanhamento_de_ocorrencia_inexistente_retorna_404(
    usuario: FlaskClient,
) -> None:
    """HU16 C8: a ocorrência precisa existir."""
    resposta = usuario.delete("/ocorrencias/999/acompanhamento")

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Ocorrência inexistente."}


def test_cancelar_acompanhamento_inexistente_retorna_404(
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C9: só é possível deixar de acompanhar o que se acompanha."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"

    resposta = outro_usuario.delete(caminho)

    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Acompanhamento não encontrado."}


def test_cancelar_acompanhamento_retorna_200_e_remove_o_registro(
    app: Flask,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C10: a conta deixa de acompanhar a ocorrência."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    resposta = outro_usuario.delete(caminho)

    assert resposta.status_code == 200
    assert resposta.get_json() == {"mensagem": "Acompanhamento removido com sucesso."}
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM acompanhamentos").fetchone()[0]
    assert total == 0


def test_consultar_acompanhamentos_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU16 C11: usuário não autenticado não consulta acompanhamentos."""
    resposta = client.get("/acompanhamentos")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_consultar_acompanhamentos_lista_as_ocorrencias_acompanhadas(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C12: a lista traz os dados das ocorrências acompanhadas."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    resposta = outro_usuario.get("/acompanhamentos")

    detalhe = usuario.get(f"/ocorrencias/{ocorrencia_do_usuario}").get_json()
    assert resposta.status_code == 200
    assert resposta.get_json() == [detalhe]


def test_consultar_acompanhamentos_sem_acompanhar_nada_retorna_lista_vazia(
    outro_usuario: FlaskClient,
) -> None:
    """HU16 C13: quem não acompanha nada recebe uma lista vazia."""
    resposta = outro_usuario.get("/acompanhamentos")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_consultar_acompanhamentos_ordena_da_mais_recente_para_antiga(
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU16 C14: mesma ordem da lista pública da HU07."""
    ids = []
    for descricao in ("Primeiro buraco", "Segundo buraco"):
        criada = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_buraco,
                "descricao": descricao,
                "latitude": -15.79,
                "longitude": -47.88,
            },
        )
        assert criada.status_code == 201
        ids.append(criada.get_json()["id"])
        caminho = f"/ocorrencias/{ids[-1]}/acompanhamento"
        assert outro_usuario.post(caminho).status_code == 201

    resposta = outro_usuario.get("/acompanhamentos")

    assert [item["id"] for item in resposta.get_json()] == [ids[1], ids[0]]


def test_consultar_acompanhamentos_nao_mostra_os_de_outras_contas(
    client: FlaskClient,
    conta_logada: dict[str, str],
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU16 C15: a lista pertence a cada conta."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    resposta = client.get("/acompanhamentos")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_excluir_conta_remove_os_acompanhamentos_dela(
    app: Flask,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
) -> None:
    """HU03 x HU16: sem conta, não há quem acompanhe."""
    caminho = f"/ocorrencias/{ocorrencia_do_usuario}/acompanhamento"
    assert outro_usuario.post(caminho).status_code == 201

    exclusao = outro_usuario.delete("/conta", json={"confirmar": True})

    assert exclusao.status_code == 204
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM acompanhamentos").fetchone()[0]
    assert total == 0
