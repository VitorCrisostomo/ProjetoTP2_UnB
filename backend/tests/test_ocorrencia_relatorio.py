"""Testes de relatórios administrativos."""

from flask.testing import FlaskClient


def test_relatorio_sem_autenticacao_retorna_401(
    client: FlaskClient,
) -> None:
    """HU17: exige autenticação para consultar relatórios."""

    resposta = client.get("/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31")

    assert resposta.status_code == 401
    assert resposta.get_json() == {"erro": "Não autenticado."}


def test_relatorio_solicitado_por_usuario_retorna_403(
    usuario: FlaskClient,
) -> None:
    """HU17: restringe relatórios aos administradores."""

    resposta = usuario.get("/ocorrencias/relatorio?inicio=2026-01-01&fim=2026-12-31")

    assert resposta.status_code == 403
    assert resposta.get_json() == {"erro": "Sem permissão."}


def test_relatorio_sem_periodo_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: exige a seleção do período do relatório."""

    resposta = administrador.get("/ocorrencias/relatorio")

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Período obrigatório."}


def test_relatorio_com_data_invalida_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: rejeita datas inválidas no período selecionado."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-02-30&fim=2026-12-31"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Data inválida."}


def test_relatorio_com_periodo_invertido_retorna_400(
    administrador: FlaskClient,
) -> None:
    """HU17: impede a seleção de um período invertido."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2026-12-31&fim=2026-01-01"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "Período inválido."}


def test_relatorio_de_periodo_sem_registros(
    administrador: FlaskClient,
) -> None:
    """HU17: apresenta um relatório de período sem atividades."""

    resposta = administrador.get(
        "/ocorrencias/relatorio?inicio=2000-01-01&fim=2000-12-31"
    )

    assert resposta.status_code == 200

    assert resposta.get_json() == {
        "inicio": "2000-01-01",
        "fim": "2000-12-31",
        "total_ocorrencias": 0,
        "total_usuarios": 0,
        "total_pesquisas": 0,
        "por_tipo": [],
        "por_regiao": [],
    }
