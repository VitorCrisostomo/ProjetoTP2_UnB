"""Preferências independentes de tipo e região da conta."""

import json

from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.db import get_db

REGIOES = "/notificacoes/preferencias/regioes"


def test_catalogo_e_envio_por_regiao(
    administrador: FlaskClient,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    ocorrencia_do_usuario: int,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    regiao = administrador.post(
        "/regioes",
        json=dict(
            nome="Asa Norte", lat_min=-15.8, lat_max=-15.7, lon_min=-47.9, lon_max=-47.8
        ),
    ).get_json()["id"]
    chuva = administrador.post("/tipos", json={"nome": "Chuva"}).get_json()["id"]
    dados = dict(
        tipo_id=tipo_buraco,
        latitude=-15.79,
        longitude=-47.88,
        descricao="Buraco na pista",
    )
    assert usuario.post("/ocorrencias", json=dados).status_code == 201
    assert (
        usuario.post(
            "/ocorrencias", json={**dados, "tipo_id": chuva, "latitude": -16.0}
        ).status_code
        == 201
    )
    norte = f"{REGIOES}/{regiao}/tipos/{tipo_buraco}"
    plano = f"{REGIOES}/{regiao_df}/tipos/{tipo_buraco}"
    for caminho in (norte, plano, norte):
        assert outro_usuario.put(caminho).status_code == 204
    assert outro_usuario.get(REGIOES).get_json() == [
        {
            "id": regiao,
            "nome": "Asa Norte",
            "tipos": [{"id": tipo_buraco, "nome": "Buraco", "habilitado": True}],
        },
        {
            "id": regiao_df,
            "nome": "Plano Piloto",
            "tipos": [
                {"id": tipo_buraco, "nome": "Buraco", "habilitado": True},
                {"id": chuva, "nome": "Chuva", "habilitado": False},
            ],
        },
    ]
    assert not usuario.get(REGIOES).get_json()[0]["tipos"][0]["habilitado"]
    assert usuario.post("/ocorrencias", json=dados).status_code == 201
    assert len(outro_usuario.get("/notificacoes").get_json()) == 1
    for _ in range(2):
        assert outro_usuario.delete(plano).status_code == 204
    assert (
        usuario.post("/ocorrencias", json={**dados, "latitude": -16.0}).status_code
        == 201
    )
    assert len(outro_usuario.get("/notificacoes").get_json()) == 1
    assert usuario.post("/ocorrencias", json=dados).status_code == 201
    assert len(outro_usuario.get("/notificacoes").get_json()) == 2


def test_catalogo_vazio_e_acesso(
    client: FlaskClient,
    usuario: FlaskClient,
    regiao_df: int,
    tipo_buraco: int,
) -> None:
    caminho = f"{REGIOES}/{regiao_df}/tipos/{tipo_buraco}"
    assert client.get(REGIOES).status_code == 401
    assert client.put(caminho).status_code == 401
    assert client.delete(caminho).status_code == 401
    assert usuario.get(REGIOES).get_json() == [
        {"id": regiao_df, "nome": "Plano Piloto", "tipos": []}
    ]
    assert usuario.put(caminho).status_code == 400


def test_migracao_preserva_escolhas_e_permite_cancelar_sem_ocorrencias(
    app: Flask,
    usuario: FlaskClient,
    regiao_df: int,
    tipo_buraco: int,
) -> None:
    conta = usuario.get("/conta").get_json()["id"]
    with app.app_context():
        banco = get_db()
        banco.execute("DROP VIEW tipos_presentes_por_regiao")
        banco.execute("DROP TABLE preferencias_notificacao")
        banco.execute("""CREATE TABLE preferencias_notificacao (
            conta_id INTEGER PRIMARY KEY, regiao_id INTEGER, tipos_ids TEXT)""")
        banco.execute(
            "INSERT INTO preferencias_notificacao VALUES (?, ?, ?)",
            (conta, regiao_df, json.dumps([tipo_buraco])),
        )
        banco.commit()
    # O servidor pode ser iniciado diretamente pelo Flask, sem executar init-db.
    for _ in range(2):
        cliente = create_app(dict(app.config)).test_client()
        assert (
            cliente.post(
                "/login", json={"email": "usuario@papel.teste.com", "senha": "Senha123"}
            ).status_code
            == 200
        )
        resposta = cliente.get(REGIOES)
        assert resposta.status_code == 200
    tipos = resposta.get_json()[0]["tipos"]
    assert tipos == [{"id": tipo_buraco, "nome": "Buraco", "habilitado": True}]
    assert (
        usuario.delete(f"{REGIOES}/{regiao_df}/tipos/{tipo_buraco}").status_code == 204
    )
    assert usuario.get(REGIOES).get_json()[0]["tipos"] == []
