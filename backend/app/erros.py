"""Erros de negócio convertidos em respostas JSON pela fábrica da aplicação."""


class ErroApi(Exception):
    """Erro com mensagem para o usuário e status HTTP correspondente."""

    status = 400


class DadosInvalidosError(ErroApi):
    """Os dados enviados não respeitam as regras do sistema."""


class NaoAutenticadoError(ErroApi):
    """A operação exige uma sessão válida."""

    status = 401


class SemPermissaoError(ErroApi):
    """A conta autenticada não pode realizar a operação."""

    status = 403


class NaoEncontradoError(ErroApi):
    """O registro procurado não existe."""

    status = 404


class ConflitoError(ErroApi):
    """A operação conflita com o estado atual (duplicidade, por exemplo)."""

    status = 409


class LocalizacaoNaoPermitidaError(ErroApi):
    """A ocorrência está fora das regiões permitidas."""

    status = 422
