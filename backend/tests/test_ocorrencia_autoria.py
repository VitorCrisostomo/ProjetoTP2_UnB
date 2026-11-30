"""Verifica o registro e a migração do nome do autor."""

from flask import Flask
from flask.testing import FlaskClient

from app.db import get_db, init_db


def test_ocorrencia_registra_nome_da_sessao(
    usuario: FlaskClient, tipo_buraco: int, regiao_df: int
) -> None:
    conta = usuario.get("/conta").get_json()
    cadastro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco na via",
            "latitude": -15.79,
            "longitude": -47.88,
            "autor_nome": "Nome enviado no formulário",
        },
    )
    assert cadastro.status_code == 201
    dados = cadastro.get_json()
    assert dados["autor_nome"] == conta["nome"]
    assert (
        usuario.put(
            "/conta",
            json={"nome": "Nome novo", "email": conta["email"], "confirmar": True},
        ).status_code
        == 200
    )
    detalhe = usuario.get(f"/ocorrencias/{dados['id']}")
    assert detalhe.get_json()["autor_nome"] == conta["nome"]


def test_migracao_preenche_autoria_quando_a_conta_existe(
    app: Flask, usuario: FlaskClient, tipo_buraco: int
) -> None:
    conta = usuario.get("/conta").get_json()
    with app.app_context():
        conexao = get_db()
        conexao.execute("ALTER TABLE ocorrencias DROP COLUMN autor_nome")
        conexao.executemany(
            """
            INSERT INTO ocorrencias
                (autor_id, tipo_id, descricao, latitude, longitude, criada_em)
            VALUES (?, ?, 'Registro antigo', -15.79, -47.88, '2026-01-01')
            """,
            [(conta["id"], tipo_buraco), (9999, tipo_buraco)],
        )
        conexao.commit()
        init_db()
        init_db()

    dados = usuario.get("/ocorrencias").get_json()
    nomes = {item["autor_id"]: item["autor_nome"] for item in dados}
    assert nomes == {conta["id"]: conta["nome"], 9999: None}
