"""Testes dos endpoints de acompanhamento de ocorrências (HU16)."""

from flask.testing import FlaskClient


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
