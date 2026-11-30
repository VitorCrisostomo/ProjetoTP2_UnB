-- Retângulo aproximado para testes manuais na Asa Norte, Asa Sul e Eixo Monumental.
INSERT INTO regioes (nome, lat_min, lat_max, lon_min, lon_max)
SELECT 'Plano Piloto', -15.85, -15.72, -47.94, -47.85
WHERE NOT EXISTS (SELECT 1 FROM regioes WHERE nome = 'Plano Piloto');
