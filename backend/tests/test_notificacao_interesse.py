"""Testes dos avisos de ocorrências novas por preferência (HU10)."""

from flask import Flask
from flask.testing import FlaskClient
from werkzeug.test import TestResponse

from app.db import get_db


def _preferir(
    app: Flask, cliente: FlaskClient, tipos_ids: list[int], regiao_id: int
) -> None:
    """Grava a preferência direto no banco, mesmo sem ocorrências na região."""
    conta_id = cliente.get("/conta").get_json()["id"]
    with app.app_context(), get_db() as conexao:
        conexao.executemany(
            "INSERT INTO preferencias_notificacao VALUES (?, ?, ?)",
            [(conta_id, regiao_id, tipo_id) for tipo_id in tipos_ids],
        )


def _registrar(
    cliente: FlaskClient,
    tipo_id: int,
    latitude: float = -15.79,
    longitude: float = -47.88,
) -> TestResponse:
    """Registra uma ocorrência (por padrão, dentro do Plano Piloto)."""
    return cliente.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_id,
            "descricao": "Buraco grande na via",
            "latitude": latitude,
            "longitude": longitude,
        },
    )


def test_registrar_ocorrencia_notifica_quem_tem_preferencia_correspondente(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C16: a preferência de tipo e região gera o aviso."""
    _preferir(app, outro_usuario, [tipo_buraco], regiao_df)

    registro = _registrar(usuario, tipo_buraco)
    assert registro.status_code == 201

    notificacoes = outro_usuario.get("/notificacoes").get_json()

    assert len(notificacoes) == 1
    assert notificacoes[0]["tipo"] == "interesse"
    assert notificacoes[0]["ocorrencia_id"] == registro.get_json()["id"]
    assert notificacoes[0]["mensagem"] == (
        "Nova ocorrência de Buraco na sua região de interesse."
    )


def test_autor_nao_e_notificado_da_propria_ocorrencia(
    app: Flask,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C17: quem registra não recebe aviso da própria ocorrência."""
    _preferir(app, usuario, [tipo_buraco], regiao_df)

    assert _registrar(usuario, tipo_buraco).status_code == 201

    assert usuario.get("/notificacoes").get_json() == []


def test_tipo_nao_escolhido_nao_gera_aviso(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C18: só os tipos escolhidos geram aviso."""
    cadastro = administrador.post("/tipos", json={"nome": "Alagamento"})
    assert cadastro.status_code == 201
    _preferir(app, outro_usuario, [cadastro.get_json()["id"]], regiao_df)

    assert _registrar(usuario, tipo_buraco).status_code == 201

    assert outro_usuario.get("/notificacoes").get_json() == []


def test_ocorrencia_fora_da_regiao_de_interesse_nao_gera_aviso(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C19: a região de interesse limita os avisos."""
    cadastro = administrador.post(
        "/regioes",
        json={
            "nome": "Sao Paulo",
            "lat_min": -23.7,
            "lat_max": -23.4,
            "lon_min": -46.8,
            "lon_max": -46.4,
        },
    )
    assert cadastro.status_code == 201
    _preferir(app, outro_usuario, [tipo_buraco], cadastro.get_json()["id"])

    assert _registrar(usuario, tipo_buraco).status_code == 201

    assert outro_usuario.get("/notificacoes").get_json() == []


def test_preferencia_cancelada_nao_gera_aviso(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C20: cancelar a preferência interrompe os avisos."""
    _preferir(app, outro_usuario, [tipo_buraco], regiao_df)
    preferencia = f"/notificacoes/preferencias/regioes/{regiao_df}/tipos/{tipo_buraco}"
    assert outro_usuario.delete(preferencia).status_code == 204

    assert _registrar(usuario, tipo_buraco).status_code == 201

    assert outro_usuario.get("/notificacoes").get_json() == []


def test_ocorrencia_recusada_nao_gera_aviso(
    app: Flask,
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C21: se o registro falha (422), ninguém é avisado."""
    _preferir(app, outro_usuario, [tipo_buraco], regiao_df)

    registro = _registrar(usuario, tipo_buraco, latitude=0.0, longitude=0.0)
    assert registro.status_code == 422

    assert outro_usuario.get("/notificacoes").get_json() == []


def test_todas_as_contas_interessadas_sao_notificadas(
    app: Flask,
    client: FlaskClient,
    conta_logada: dict[str, str],
    usuario: FlaskClient,
    outro_usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU10 C22: cada conta com preferência correspondente recebe um aviso."""
    _preferir(app, client, [tipo_buraco], regiao_df)
    _preferir(app, outro_usuario, [tipo_buraco], regiao_df)

    assert _registrar(usuario, tipo_buraco).status_code == 201

    assert len(client.get("/notificacoes").get_json()) == 1
    assert len(outro_usuario.get("/notificacoes").get_json()) == 1
