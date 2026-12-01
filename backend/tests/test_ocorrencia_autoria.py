"""Verifica o registro do nome do autor."""

from flask.testing import FlaskClient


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
