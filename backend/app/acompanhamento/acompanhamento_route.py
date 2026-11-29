"""Endpoints de acompanhamento de ocorrências."""

from flask import Blueprint, Response

from app.auth import nao_autenticado

acompanhamento_bp = Blueprint("acompanhamento", __name__)


@acompanhamento_bp.post("/ocorrencias/<int:ocorrencia_id>/acompanhamento")
def registrar_acompanhamento(ocorrencia_id: int) -> tuple[Response, int]:
    """Passa a acompanhar uma ocorrência registrada por outro usuário."""

    return nao_autenticado()
