INSERT INTO tipos_ocorrencia (nome) VALUES
    ('Iluminação pública'), ('Buraco na via'), ('Descarte irregular'), ('Calçada danificada')
ON CONFLICT(nome) DO NOTHING;
