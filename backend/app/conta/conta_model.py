"""Entidade Conta e papéis de acesso."""

from dataclasses import dataclass

USUARIO = "usuario"
ADMINISTRADOR = "administrador"
PAPEIS = (USUARIO, ADMINISTRADOR)


@dataclass(frozen=True)
class Conta:
    """Conta cadastrada. O administrador também exerce a moderação."""

    id: int
    nome: str
    email: str
    senha_hash: str
    papel: str = USUARIO
    restrita: bool = False

    def dados_publicos(self) -> dict[str, object]:
        """Dados que a API pode devolver (nunca o hash da senha)."""

        return {
            "id": self.id,
            "nome": self.nome,
            "email": self.email,
            "papel": self.papel,
            "restrita": self.restrita,
        }
