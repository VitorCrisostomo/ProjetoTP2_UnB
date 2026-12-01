-- Esquema do banco SQLite. Pode ser executado várias vezes sem apagar dados.

CREATE TABLE IF NOT EXISTS contas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    papel TEXT NOT NULL DEFAULT 'usuario',
    restrita INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tipos_ocorrencia (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    ativo INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS regioes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    lat_min REAL NOT NULL,
    lat_max REAL NOT NULL,
    lon_min REAL NOT NULL,
    lon_max REAL NOT NULL
);

-- autor_nome guarda o nome do autor no momento do registro.
CREATE TABLE IF NOT EXISTS ocorrencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    autor_id INTEGER NOT NULL,
    autor_nome TEXT,
    tipo_id INTEGER NOT NULL,
    descricao TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    criada_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS votos (
    ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencias(id) ON DELETE CASCADE,
    conta_id INTEGER NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
    valor INTEGER NOT NULL DEFAULT 1 CHECK (valor IN (-1, 1)),
    PRIMARY KEY (ocorrencia_id, conta_id)
);

CREATE TABLE IF NOT EXISTS acompanhamentos (
    ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencias(id) ON DELETE CASCADE,
    conta_id INTEGER NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
    PRIMARY KEY (ocorrencia_id, conta_id)
);

CREATE TABLE IF NOT EXISTS notificacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conta_id INTEGER NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
    tipo TEXT NOT NULL,
    ocorrencia_id INTEGER NOT NULL,
    mensagem TEXT NOT NULL,
    criada_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS preferencias_notificacao (
    conta_id INTEGER NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
    regiao_id INTEGER NOT NULL REFERENCES regioes(id) ON DELETE CASCADE,
    tipo_id INTEGER NOT NULL REFERENCES tipos_ocorrencia(id) ON DELETE CASCADE,
    PRIMARY KEY (conta_id, regiao_id, tipo_id)
);

-- Atividades usadas pelo relatório administrativo (acessos e pesquisas).
CREATE TABLE IF NOT EXISTS atividades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conta_id INTEGER,
    tipo TEXT NOT NULL,
    criada_em TEXT NOT NULL
);

-- Tipos ativos que já têm ocorrências dentro de cada região.
CREATE VIEW IF NOT EXISTS tipos_presentes_por_regiao AS
SELECT DISTINCT r.id AS regiao_id, o.tipo_id
FROM regioes r
JOIN ocorrencias o
    ON o.latitude BETWEEN r.lat_min AND r.lat_max
    AND o.longitude BETWEEN r.lon_min AND r.lon_max
JOIN tipos_ocorrencia t ON t.id = o.tipo_id AND t.ativo = 1;
