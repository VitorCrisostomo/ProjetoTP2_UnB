"""Testes dos endpoints de regiões permitidas (HU18)."""

from flask.testing import FlaskClient


def test_cadastrar_regiao_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU18 C1: usuário não autenticado não define regiões."""
    response = client.post("/regioes", json={"nome": "Plano Piloto"})

    assert response.status_code == 401
    assert response.get_json() == {"erro": "Não autenticado."}


def test_cadastrar_regiao_como_usuario_comum_retorna_403(usuario: FlaskClient) -> None:
    """HU18 C2: somente administrador define regiões."""
    response = usuario.post("/regioes", json={"nome": "Plano Piloto"})

    assert response.status_code == 403
    assert response.get_json() == {"erro": "Sem permissão."}


def test_cadastrar_regiao_sem_limites_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: a região precisa informar os quatro limites."""
    response = administrador.post("/regioes", json={"nome": "Plano Piloto"})

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_cadastrar_regiao_com_latitudes_invertidas_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: a latitude mínima deve ser menor que a máxima."""
    response = administrador.post(
        "/regioes",
        json={
            "nome": "Plano Piloto",
            "lat_min": -15.4,
            "lat_max": -16.1,
            "lon_min": -48.3,
            "lon_max": -47.3,
        },
    )

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_cadastrar_regiao_com_longitudes_invertidas_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: a longitude mínima deve ser menor que a máxima."""
    response = administrador.post(
        "/regioes",
        json={
            "nome": "Plano Piloto",
            "lat_min": -16.1,
            "lat_max": -15.4,
            "lon_min": -47.3,
            "lon_max": -48.3,
        },
    )

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_cadastrar_regiao_valida_retorna_201(administrador: FlaskClient) -> None:
    """HU18 C4: a região válida é gravada e devolvida com seu identificador."""
    response = administrador.post(
        "/regioes",
        json={
            "nome": "Plano Piloto",
            "lat_min": -16.1,
            "lat_max": -15.4,
            "lon_min": -48.3,
            "lon_max": -47.3,
        },
    )

    assert response.status_code == 201
    dados = response.get_json()
    assert dados["nome"] == "Plano Piloto"
    assert dados["lat_min"] == -16.1
    assert dados["lat_max"] == -15.4
    assert dados["lon_min"] == -48.3
    assert dados["lon_max"] == -47.3
    assert isinstance(dados["id"], int)


def test_listar_regioes_devolve_as_regioes_sem_exigir_login(
    client: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """A lista de regiões permitidas é pública."""
    administrador.post(
        "/regioes",
        json={
            "nome": "Plano Piloto",
            "lat_min": -16.1,
            "lat_max": -15.4,
            "lon_min": -48.3,
            "lon_max": -47.3,
        },
    )

    response = client.get("/regioes")

    assert response.status_code == 200
    nomes = [regiao["nome"] for regiao in response.get_json()]
    assert nomes == ["Plano Piloto"]


def test_atualizar_regiao_sem_login_retorna_401(client: FlaskClient) -> None:
    """HU18 C1: usuário não autenticado não modifica regiões."""
    response = client.put("/regioes/1", json={"nome": "Novo nome"})

    assert response.status_code == 401
    assert response.get_json() == {"erro": "Não autenticado."}


def test_atualizar_regiao_como_usuario_comum_retorna_403(usuario: FlaskClient) -> None:
    """HU18 C2: somente administrador modifica regiões."""
    response = usuario.put("/regioes/1", json={"nome": "Novo nome"})

    assert response.status_code == 403
    assert response.get_json() == {"erro": "Sem permissão."}


def test_atualizar_regiao_inexistente_retorna_404(
    administrador: FlaskClient,
) -> None:
    """Não é possível modificar uma região que não existe."""
    response = administrador.put("/regioes/9999", json={"nome": "Novo nome"})

    assert response.status_code == 404
    assert response.get_json() == {"erro": "Região inexistente."}


REGIAO_VALIDA = {
    "nome": "Plano Piloto",
    "lat_min": -16.1,
    "lat_max": -15.4,
    "lon_min": -48.3,
    "lon_max": -47.3,
}


def test_atualizar_regiao_com_dados_invalidos_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: dados inválidos são recusados."""
    regiao_id = administrador.post("/regioes", json=REGIAO_VALIDA).get_json()["id"]

    response = administrador.put(f"/regioes/{regiao_id}", json={"nome": "Novo nome"})

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_atualizar_regiao_valida_altera_os_dados(
    client: FlaskClient,
    administrador: FlaskClient,
) -> None:
    """HU18 C4: os novos dados são gravados e passam a ser listados."""
    regiao_id = administrador.post("/regioes", json=REGIAO_VALIDA).get_json()["id"]
    novos_dados = {**REGIAO_VALIDA, "nome": "Asa Sul", "lat_max": -15.5}

    response = administrador.put(f"/regioes/{regiao_id}", json=novos_dados)

    assert response.status_code == 200
    assert response.get_json() == {"id": regiao_id, **novos_dados}
    nomes = [regiao["nome"] for regiao in client.get("/regioes").get_json()]
    assert nomes == ["Asa Sul"]


def test_cadastrar_regiao_sem_corpo_json_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: requisição sem JSON válido é recusada."""
    response = administrador.post("/regioes", data="texto puro")

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_cadastrar_regiao_com_nome_vazio_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU18 C3: a região precisa de um nome."""
    response = administrador.post(
        "/regioes",
        json={**REGIAO_VALIDA, "nome": " "},
    )

    assert response.status_code == 400
    assert response.get_json() == {"erro": "Região inválida."}


def test_excluir_regiao_exige_administrador_e_confirmacao(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    regiao_df: int,
) -> None:
    url = f"/regioes/{regiao_df}"
    assert client.delete(url, json={"confirmar": True}).status_code == 401
    assert usuario.delete(url, json={"confirmar": True}).status_code == 403
    assert administrador.delete(url).status_code == 400
    assert administrador.delete(url, json={"confirmar": True}).status_code == 204
    assert administrador.delete(url, json={"confirmar": True}).status_code == 404
    assert client.get("/regioes").get_json() == []
