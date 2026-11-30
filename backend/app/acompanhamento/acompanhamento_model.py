"""Erros do acompanhamento de ocorrências."""


class AcompanhamentoDuplicadoError(Exception):
    """Indica que a conta já acompanha a ocorrência."""


class AcompanhamentoNaoEncontradoError(Exception):
    """Indica que a conta não acompanha a ocorrência."""
