"""Fábrica da aplicação Flask do Projeto TP2."""

from datetime import timedelta
from os import environ
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify

from app import db
from app.acompanhamento.acompanhamento_route import acompanhamento_bp
from app.conta.conta_cli import criar_moderador_command, definir_papel_command
from app.conta.conta_route import conta_bp
from app.erros import ErroApi
from app.estatistica.estatistica_route import estatistica_bp
from app.notificacao.notificacao_route import notificacao_bp
from app.ocorrencia.ocorrencia_route import ocorrencia_bp
from app.preferencia.preferencia_route import preferencia_bp
from app.regiao.regiao_route import regiao_bp
from app.tipo.tipo_route import tipo_bp
from app.voto.voto_route import voto_bp


def responder_erro(erro: ErroApi) -> tuple[Response, int]:
    """Converte um erro de negócio em ``{"erro": mensagem}`` com o status dele."""

    return jsonify({"erro": str(erro)}), erro.status


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Cria uma aplicação com configuração e banco isoláveis para testes."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / "tp2.sqlite3"),
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=15),
        SESSION_REFRESH_EACH_REQUEST=False,
    )
    app.config["SECRET_KEY"] = environ.get("TP2_SECRET_KEY")
    if test_config is not None:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    with app.app_context():
        db.init_db()
    app.register_blueprint(conta_bp)
    app.register_blueprint(acompanhamento_bp)
    app.register_blueprint(notificacao_bp)
    app.register_blueprint(preferencia_bp)
    app.register_blueprint(ocorrencia_bp)
    app.register_blueprint(regiao_bp)
    app.register_blueprint(tipo_bp)
    app.register_blueprint(estatistica_bp)
    app.register_blueprint(voto_bp)
    app.register_error_handler(ErroApi, responder_erro)
    app.cli.add_command(definir_papel_command)
    app.cli.add_command(criar_moderador_command)

    @app.get("/health")
    def health() -> dict[str, str]:
        """Informa que o servidor está respondendo."""
        return {"status": "ok"}

    return app
