from flask.testing import FlaskClient
from itsdangerous import TimestampSigner
from pytest import MonkeyPatch


def test_sessao_expira_apos_15_minutos_sem_renovar(
    client: FlaskClient, conta_cadastrada: dict[str, str], monkeypatch: MonkeyPatch
) -> None:
    inicio = TimestampSigner("teste").get_timestamp()
    agora = inicio
    monkeypatch.setattr(TimestampSigner, "get_timestamp", lambda _signer: agora)

    login = client.post("/login", json=conta_cadastrada)
    assert login.status_code == 200
    assert "Expires=" in login.headers["Set-Cookie"]

    agora = inicio + 899
    consulta = client.get("/conta")
    assert consulta.status_code == 200
    assert "Set-Cookie" not in consulta.headers

    agora = inicio + 901
    assert client.get("/conta").status_code == 401
