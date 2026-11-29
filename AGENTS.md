# Convenção de commits

Faça commits separados por tipo de alteração. Use o formato
`tipo(entidade): descrição` em português, com um escopo que identifique a área
alterada. Ao desenvolver em TDD, registre os testes antes da implementação.

| Tipo | Quando usar | Exemplo |
| --- | --- | --- |
| `feat` | Nova funcionalidade ou recurso | `feat(usuario): adiciona cadastro de usuario` |
| `fix` | Correção de bug | `fix(pedido): corrige calculo do total de pedido` |
| `test` | Adição ou ajuste de testes | `test(usuario): testa a criacao de usuario` |
| `refactor` | Refatoração sem alterar comportamento | `refactor(auth): simplifica validacao de auth` |
| `docs` | Documentação | `docs(api): documenta endpoints de api` |
| `style` | Formatação, espaços e ajustes de estilo | `style(produto): formata codigo de produto` |
| `chore` | Manutenção, dependências e configurações | `chore(deps): atualiza dependencias de projeto` |
| `perf` | Melhoria de desempenho | `perf(relatorio): otimiza consulta de relatorio` |
| `ci` | Configurações de CI/CD | `ci(deploy): ajusta workflow de deploy` |
| `build` | Sistema de build ou pacotes externos | `build(docker): ajusta imagem de docker` |
| `revert` | Reversão de commit anterior | `revert(pagamento): reverte alteracao de pagamento` |
