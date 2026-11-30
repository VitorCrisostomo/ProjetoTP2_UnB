"""Testes da listagem administrativa de contas."""

from flask.testing import FlaskClient


def test_lista_contas_exige_administrador(
    client: FlaskClient, usuario: FlaskClient
) -> None:
    assert client.get("/contas").status_code == 401
    assert usuario.get("/contas").status_code == 403


def test_lista_contas_expoe_apenas_dados_administrativos(
    administrador: FlaskClient, conta_alvo: int
) -> None:
    restricao = administrador.put(
        f"/contas/{conta_alvo}/restricao", json={"restrita": True}
    )
    assert restricao.status_code == 200
    resposta = administrador.get("/contas")
    assert resposta.status_code == 200
    contas = resposta.get_json()
    assert len(contas) == 2
    assert all(
        set(conta) == {"id", "nome", "email", "papel", "restrita"} for conta in contas
    )
    assert (
        next(conta for conta in contas if conta["id"] == conta_alvo)["restrita"] is True
    )


def test_administrador_so_pode_modificar_outra_conta(
    administrador: FlaskClient, usuario: FlaskClient, conta_alvo: int
) -> None:
    propria_id = administrador.get("/conta").get_json()["id"]
    confirmar = {"confirmar": True}
    assert (
        administrador.put(
            f"/contas/{propria_id}/restricao", json={"restrita": True}
        ).status_code
        == 403
    )
    assert (
        administrador.delete(f"/contas/{propria_id}", json=confirmar).status_code == 403
    )
    assert usuario.delete(f"/contas/{conta_alvo}", json=confirmar).status_code == 403
    assert administrador.delete(f"/contas/{conta_alvo}").status_code == 400
    assert (
        administrador.delete(f"/contas/{conta_alvo}", json=confirmar).status_code == 204
    )
    assert (
        administrador.delete(f"/contas/{conta_alvo}", json=confirmar).status_code == 404
    )
    assert administrador.get("/conta").status_code == 200
