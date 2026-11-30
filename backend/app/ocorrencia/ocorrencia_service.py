"""Regras de negócio das ocorrências."""

import sqlite3
from collections import Counter
from datetime import UTC, date, datetime

from app.conta.conta_model import (
    ADMINISTRADOR,
    Conta,
    DadosInvalidosError,
)
from app.notificacao.notificacao_service import notificar_alteracao
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
    Ocorrencia,
    OcorrenciaNaoEncontradaError,
    SemPermissaoOcorrenciaError,
    VotoDuplicadoError,
    VotoNaoEncontradoError,
)
from app.ocorrencia.ocorrencia_repository import (
    alterar_ocorrencia,
    buscar_ocorrencia_por_id,
    contar_pesquisas,
    contar_usuarios_ativos,
    inserir_atividade,
    inserir_ocorrencia,
    inserir_voto,
    listar_ocorrencias,
    remover_ocorrencia,
    remover_voto,
)
from app.regiao.regiao_model import RegiaoNaoEncontradaError
from app.regiao.regiao_repository import buscar_regiao_por_id
from app.regiao.regiao_service import listar_regioes
from app.tipo.tipo_repository import buscar_tipo_por_id


def validar_tipo_ativo(
    conexao: sqlite3.Connection,
    tipo_id: object,
) -> int:
    """Exige um tipo de ocorrência existente e ativo."""

    if isinstance(tipo_id, bool) or not isinstance(tipo_id, int):
        raise DadosInvalidosError("Tipo inválido.")

    tipo = buscar_tipo_por_id(conexao, tipo_id)

    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")

    return tipo.id


def validar_descricao(descricao: object) -> str:
    """Exige uma descrição preenchida."""

    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")

    return descricao.strip()


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    dados: object,
) -> Ocorrencia:
    """Valida e registra uma nova ocorrência."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = validar_descricao(campos.get("descricao"))

    latitude = campos.get("latitude")
    longitude = campos.get("longitude")

    if (
        isinstance(latitude, bool)
        or isinstance(longitude, bool)
        or not isinstance(latitude, int | float)
        or not isinstance(longitude, int | float)
    ):
        raise DadosInvalidosError("Localização não obtida.")

    regioes = listar_regioes(conexao)

    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")

    if not any(
        regiao.lat_min <= latitude <= regiao.lat_max
        and regiao.lon_min <= longitude <= regiao.lon_max
        for regiao in regioes
    ):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    return inserir_ocorrencia(
        conexao,
        conta.id,
        tipo_id,
        descricao,
        float(latitude),
        float(longitude),
        criada_em,
        autor_nome=conta.nome,
    )


def obter_ocorrencia(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
) -> Ocorrencia:
    """Devolve uma ocorrência pelo identificador."""

    ocorrencia = buscar_ocorrencia_por_id(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia is None:
        raise OcorrenciaNaoEncontradaError("Ocorrência inexistente.")

    return ocorrencia


def editar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: object,
) -> Ocorrencia:
    """Valida e atualiza uma ocorrência do próprio autor."""

    ocorrencia = obter_ocorrencia(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia.autor_id != conta.id:
        raise SemPermissaoOcorrenciaError("Sem permissão.")

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = validar_tipo_ativo(
        conexao,
        campos.get("tipo_id"),
    )

    descricao = validar_descricao(
        campos.get("descricao"),
    )

    alterada = alterar_ocorrencia(
        conexao,
        ocorrencia_id,
        tipo_id,
        descricao,
    )

    notificar_alteracao(conexao, alterada, "alterada")

    return alterada


def excluir_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    dados: object,
) -> None:
    """Valida a permissão e exclui uma ocorrência."""

    ocorrencia = obter_ocorrencia(
        conexao,
        ocorrencia_id,
    )

    if ocorrencia.autor_id != conta.id and conta.papel != ADMINISTRADOR:
        raise SemPermissaoOcorrenciaError("Sem permissão.")

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    if campos.get("confirmar") is not True:
        raise DadosInvalidosError("Confirmação obrigatória.")

    notificar_alteracao(conexao, ocorrencia, "excluída")

    remover_ocorrencia(
        conexao,
        ocorrencia_id,
    )


def obter_ocorrencias(
    conexao: sqlite3.Connection,
    tipo_id: int | None = None,
) -> list[Ocorrencia]:
    """Devolve ocorrências, opcionalmente filtradas por tipo."""

    return listar_ocorrencias(conexao, tipo_id)


def _distribuicao_por_tipo(
    ocorrencias: list[Ocorrencia],
) -> list[dict[str, object]]:
    """Agrupa as ocorrências por tipo."""

    contagem = Counter(
        (ocorrencia.tipo_id, ocorrencia.tipo) for ocorrencia in ocorrencias
    )

    return [
        {
            "tipo_id": tipo_id,
            "tipo": tipo,
            "total": total,
        }
        for (tipo_id, tipo), total in sorted(contagem.items())
    ]


def obter_estatisticas(
    conexao: sqlite3.Connection,
    regiao_id: int,
) -> dict[str, object]:
    """Calcula estatísticas de uma região geográfica."""

    regiao = buscar_regiao_por_id(
        conexao,
        regiao_id,
    )

    if regiao is None:
        raise RegiaoNaoEncontradaError("Região inexistente.")

    ocorrencias = [
        ocorrencia
        for ocorrencia in listar_ocorrencias(conexao)
        if (
            regiao.lat_min <= ocorrencia.latitude <= regiao.lat_max
            and regiao.lon_min <= ocorrencia.longitude <= regiao.lon_max
        )
    ]

    por_tipo = _distribuicao_por_tipo(ocorrencias)

    contagem_por_mes = Counter(ocorrencia.criada_em[:7] for ocorrencia in ocorrencias)

    evolucao = [
        {
            "mes": mes,
            "total": total,
        }
        for mes, total in sorted(contagem_por_mes.items())
    ]

    votos = conexao.execute(
        """
        SELECT COUNT(*) FILTER (WHERE v.valor = 1) AS upvotes,
               COUNT(*) FILTER (WHERE v.valor = -1) AS downvotes
        FROM votos v JOIN ocorrencias o ON o.id = v.ocorrencia_id
        WHERE o.latitude BETWEEN ? AND ? AND o.longitude BETWEEN ? AND ?
        """,
        (regiao.lat_min, regiao.lat_max, regiao.lon_min, regiao.lon_max),
    ).fetchone()
    return {
        "upvotes": votos["upvotes"],
        "downvotes": votos["downvotes"],
        "total": len(ocorrencias),
        "por_tipo": por_tipo,
        "evolucao": evolucao,
    }


def _distribuicao_por_regiao(
    conexao: sqlite3.Connection,
    ocorrencias: list[Ocorrencia],
) -> list[dict[str, object]]:
    """Agrupa as ocorrências pelas regiões geográficas."""

    distribuicao: list[dict[str, object]] = []

    regioes = sorted(
        listar_regioes(conexao),
        key=lambda regiao: regiao.id,
    )

    for regiao in regioes:
        total = sum(
            1
            for ocorrencia in ocorrencias
            if (
                regiao.lat_min <= ocorrencia.latitude <= regiao.lat_max
                and regiao.lon_min <= ocorrencia.longitude <= regiao.lon_max
            )
        )

        if total > 0:
            distribuicao.append(
                {
                    "regiao_id": regiao.id,
                    "regiao": regiao.nome,
                    "total": total,
                }
            )

    return distribuicao


def obter_relatorio(
    conexao: sqlite3.Connection,
    inicio: date,
    fim: date,
) -> dict[str, object]:
    """Apresenta o relatório administrativo do período."""

    ocorrencias = [
        ocorrencia
        for ocorrencia in listar_ocorrencias(conexao)
        if inicio <= datetime.fromisoformat(ocorrencia.criada_em).date() <= fim
    ]

    return {
        "inicio": inicio.isoformat(),
        "fim": fim.isoformat(),
        "total_ocorrencias": len(ocorrencias),
        "total_usuarios": contar_usuarios_ativos(
            conexao,
            inicio.isoformat(),
            fim.isoformat(),
        ),
        "total_pesquisas": contar_pesquisas(
            conexao,
            inicio.isoformat(),
            fim.isoformat(),
        ),
        "por_tipo": _distribuicao_por_tipo(ocorrencias),
        "por_regiao": _distribuicao_por_regiao(
            conexao,
            ocorrencias,
        ),
    }


def registrar_pesquisa(
    conexao: sqlite3.Connection,
    conta: Conta | None,
) -> None:
    """Registra uma pesquisa autenticada ou anônima."""

    conta_id = conta.id if conta is not None else None

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    inserir_atividade(
        conexao,
        conta_id,
        "pesquisa",
        criada_em,
    )


def registrar_acesso(
    conexao: sqlite3.Connection,
    conta: Conta,
) -> None:
    """Registra uma utilização autenticada do sistema."""

    criada_em = datetime.now(UTC).isoformat(timespec="seconds")

    inserir_atividade(
        conexao,
        conta.id,
        "acesso",
        criada_em,
    )


def registrar_voto(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
    valor: int = 1,
) -> None:
    """Valida e registra um voto em uma ocorrência."""
    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)

    if ocorrencia.autor_id == conta.id:
        raise SemPermissaoOcorrenciaError(
            "Não é permitido votar na própria ocorrência."
        )

    inserido = inserir_voto(conexao, ocorrencia_id, conta.id, valor)

    if not inserido:
        raise VotoDuplicadoError("Voto já registrado.")


def retirar_voto(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
) -> None:
    """Retira um voto anteriormente registrado pela conta."""
    obter_ocorrencia(conexao, ocorrencia_id)

    removido = remover_voto(conexao, ocorrencia_id, conta.id)

    if not removido:
        raise VotoNaoEncontradoError("Voto não encontrado.")
