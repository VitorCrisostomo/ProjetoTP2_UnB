"""Modelo de dados da entidade Notificacao."""

from dataclasses import dataclass

ACOMPANHAMENTO = "acompanhamento"
INTERESSE = "interesse"


@dataclass(frozen=True)
class Notificacao:
    """Aviso gravado na caixa de notificações de uma conta."""

    id: int
    conta_id: int
    tipo: str
    ocorrencia_id: int
    mensagem: str
    criada_em: str
