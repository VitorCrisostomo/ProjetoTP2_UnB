"""Entidade Notificacao."""

from dataclasses import dataclass

ACOMPANHAMENTO = "acompanhamento"
INTERESSE = "interesse"


@dataclass(frozen=True)
class Notificacao:
    """Aviso na caixa de uma conta, de acompanhamento (HU16) ou interesse (HU10)."""

    id: int
    tipo: str
    ocorrencia_id: int
    mensagem: str
    criada_em: str
