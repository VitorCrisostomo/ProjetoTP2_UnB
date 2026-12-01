Módulos da aplicação
====================

Referência gerada a partir das docstrings. Cada pacote de domínio segue as
mesmas camadas: ``*_model`` (dados), ``*_repository`` (SQL), ``*_service``
(regras de negócio) e ``*_route`` (HTTP). Erros de negócio são exceções de
``app.erros`` convertidas em ``{"erro": mensagem}`` pela fábrica da aplicação.

Infraestrutura
--------------

.. automodule:: app
   :members:

.. automodule:: app.db
   :members:

.. automodule:: app.erros
   :members:

.. automodule:: app.requisicao
   :members:

Contas (HU01–HU04, HU14)
------------------------

.. automodule:: app.conta.conta_model
   :members:

.. automodule:: app.conta.conta_repository
   :members:

.. automodule:: app.conta.conta_service
   :members:

.. automodule:: app.conta.conta_route
   :members:

.. automodule:: app.conta.conta_cli
   :members:

Tipos de ocorrência (HU15)
--------------------------

.. automodule:: app.tipo.tipo_model
   :members:

.. automodule:: app.tipo.tipo_repository
   :members:

.. automodule:: app.tipo.tipo_service
   :members:

.. automodule:: app.tipo.tipo_route
   :members:

Regiões permitidas (HU18)
-------------------------

.. automodule:: app.regiao.regiao_model
   :members:

.. automodule:: app.regiao.regiao_repository
   :members:

.. automodule:: app.regiao.regiao_service
   :members:

.. automodule:: app.regiao.regiao_route
   :members:

Ocorrências (HU05–HU09, HU13)
-----------------------------

.. automodule:: app.ocorrencia.ocorrencia_model
   :members:

.. automodule:: app.ocorrencia.ocorrencia_repository
   :members:

.. automodule:: app.ocorrencia.ocorrencia_service
   :members:

.. automodule:: app.ocorrencia.ocorrencia_route
   :members:

Votos (HU12)
------------

.. automodule:: app.voto.voto_repository
   :members:

.. automodule:: app.voto.voto_service
   :members:

.. automodule:: app.voto.voto_route
   :members:

Acompanhamento (HU16)
---------------------

.. automodule:: app.acompanhamento.acompanhamento_repository
   :members:

.. automodule:: app.acompanhamento.acompanhamento_service
   :members:

.. automodule:: app.acompanhamento.acompanhamento_route
   :members:

Notificações (HU10, HU16)
-------------------------

.. automodule:: app.notificacao.notificacao_model
   :members:

.. automodule:: app.notificacao.notificacao_repository
   :members:

.. automodule:: app.notificacao.notificacao_service
   :members:

.. automodule:: app.notificacao.notificacao_route
   :members:

Preferências de notificação (HU10)
----------------------------------

.. automodule:: app.preferencia.preferencia_repository
   :members:

.. automodule:: app.preferencia.preferencia_service
   :members:

.. automodule:: app.preferencia.preferencia_route
   :members:

Estatísticas e relatório (HU11, HU17)
-------------------------------------

.. automodule:: app.estatistica.estatistica_repository
   :members:

.. automodule:: app.estatistica.estatistica_service
   :members:

.. automodule:: app.estatistica.estatistica_route
   :members:
