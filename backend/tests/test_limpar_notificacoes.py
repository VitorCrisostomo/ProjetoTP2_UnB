from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db
from app.notificacao.notificacao_repository import inserir_notificacoes


def test_limpar_avisos_exibidos(
    app: Flask, usuario: FlaskClient, outro_usuario: FlaskClient, client: FlaskClient
) -> None:
    conta = usuario.get("/conta").get_json()["id"]
    outra = outro_usuario.get("/conta").get_json()["id"]
    with app.app_context():
        for dono, tipo in [
            (conta, "interesse"),
            (outra, "interesse"),
            (conta, "acompanhamento"),
            (conta, "interesse"),
        ]:
            inserir_notificacoes(get_db(), [dono], tipo, 1, "Aviso", "2026-11-30")
    rota = "/notificacoes/ate/3"
    assert client.delete(rota).status_code == 401
    for _ in range(2):
        assert usuario.delete(rota).status_code == 204
    assert [n["id"] for n in usuario.get("/notificacoes").get_json()] == [4]
    assert [n["id"] for n in outro_usuario.get("/notificacoes").get_json()] == [2]
