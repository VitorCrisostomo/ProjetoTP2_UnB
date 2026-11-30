"""Testes de listagem e filtragem de ocorrências."""

from flask.testing import FlaskClient


def test_listar_ocorrencias_sem_registros_retorna_lista_vazia(
    client: FlaskClient,
) -> None:
    """HU07: permite consultar ocorrências sem autenticação."""

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_listar_ocorrencias_com_registros_retorna_dados(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU07: lista ocorrências cadastradas sem exigir login."""

    cadastro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco grande na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert cadastro.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200
    assert resposta.get_json() == [cadastro.get_json()]


def test_listar_ocorrencias_ordena_da_mais_recente_para_antiga(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """Verifica a ordenação das ocorrências por registro."""

    primeira = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Primeira ocorrência",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert primeira.status_code == 201

    segunda = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Segunda ocorrência",
            "latitude": -15.80,
            "longitude": -47.89,
        },
    )

    assert segunda.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200

    assert resposta.get_json() == [
        segunda.get_json(),
        primeira.get_json(),
    ]


def test_listagem_fornece_coordenadas_para_mapa(
    client: FlaskClient,
    usuario: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU08: disponibiliza a localização das ocorrências no mapa."""

    cadastro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert cadastro.status_code == 201

    resposta = client.get("/ocorrencias")

    assert resposta.status_code == 200

    ocorrencias = resposta.get_json()

    assert len(ocorrencias) == 1

    ocorrencia = ocorrencias[0]

    assert ocorrencia["latitude"] == -15.79
    assert ocorrencia["longitude"] == -47.88
    assert ocorrencia["id"] == cadastro.get_json()["id"]


def test_listar_ocorrencias_filtradas_por_tipo(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU09: lista somente ocorrências do tipo selecionado."""

    cadastro_tipo = administrador.post(
        "/tipos",
        json={"nome": "Alagamento"},
    )

    assert cadastro_tipo.status_code == 201

    tipo_alagamento = cadastro_tipo.get_json()["id"]

    buraco = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert buraco.status_code == 201

    alagamento = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_alagamento,
            "descricao": "Via alagada",
            "latitude": -15.80,
            "longitude": -47.89,
        },
    )

    assert alagamento.status_code == 201

    resposta = client.get(f"/ocorrencias?tipo_id={tipo_buraco}")

    assert resposta.status_code == 200
    assert resposta.get_json() == [buraco.get_json()]


def test_filtrar_tipo_sem_ocorrencias_retorna_lista_vazia(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU09: retorna lista vazia quando o tipo não possui ocorrências."""

    cadastro_tipo = administrador.post(
        "/tipos",
        json={"nome": "Alagamento"},
    )

    assert cadastro_tipo.status_code == 201

    tipo_alagamento = cadastro_tipo.get_json()["id"]

    cadastro = usuario.post(
        "/ocorrencias",
        json={
            "tipo_id": tipo_buraco,
            "descricao": "Buraco na via",
            "latitude": -15.79,
            "longitude": -47.88,
        },
    )

    assert cadastro.status_code == 201

    resposta = client.get(f"/ocorrencias?tipo_id={tipo_alagamento}")

    assert resposta.status_code == 200
    assert resposta.get_json() == []


def test_filtrar_ocorrencias_com_tipo_invalido_retorna_400(
    client: FlaskClient,
) -> None:
    """HU09: rejeita um identificador de tipo inválido."""

    resposta = client.get("/ocorrencias?tipo_id=abc")

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Tipo inválido."}


def test_listar_ocorrencias_filtradas_por_mais_de_um_tipo(
    client: FlaskClient,
    usuario: FlaskClient,
    administrador: FlaskClient,
    tipo_buraco: int,
    regiao_df: int,
) -> None:
    """HU09 C4: o filtro aceita um ou mais tipos."""
    tipos = [tipo_buraco]
    for nome in ("Alagamento", "Lixo"):
        cadastro = administrador.post("/tipos", json={"nome": nome})
        assert cadastro.status_code == 201
        tipos.append(cadastro.get_json()["id"])
    criadas = []
    for tipo_id in tipos:
        registro = usuario.post(
            "/ocorrencias",
            json={
                "tipo_id": tipo_id,
                "descricao": "Problema na via",
                "latitude": -15.79,
                "longitude": -47.88,
            },
        )
        assert registro.status_code == 201
        criadas.append(registro.get_json())

    resposta = client.get(f"/ocorrencias?tipo_id={tipos[0]}&tipo_id={tipos[1]}")

    assert resposta.status_code == 200
    assert resposta.get_json() == [criadas[1], criadas[0]]
