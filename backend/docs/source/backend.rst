Backend executável
==================

Execução
--------

Dentro de ``backend``, com o ambiente virtual ativo e ``TP2_SECRET_KEY``
definida (no Windows, ``.\iniciar-backend.ps1`` faz isso):

.. code-block:: console

   python -m flask --app app init-db
   python -m flask --app app run --debug

O servidor responde em http://127.0.0.1:5000/health com ``{"status": "ok"}``.
O esquema fica em ``app/schema.sql`` e é aplicado sem apagar dados ao iniciar a
aplicação ou ao rodar ``init-db`` (arquivo ``instance/tp2.sqlite3``).

Conta de moderação
------------------

O papel ``administrador`` também exerce a moderação (HU13–HU15).

.. code-block:: console

   python -m flask --app app criar-moderador
   python -m flask --app app definir-papel EMAIL administrador

O primeiro comando cria uma conta nova pedindo nome, e-mail e senha (oculta);
o segundo promove uma conta existente. No Windows, ``.\criar-moderador.ps1``
executa o primeiro.
