# Casos de teste — EX5 (Neo4j / AuraDB)

Pré-condições: instância AuraDB Free com status **Running**, `.env` preenchido (usuário copiado do arquivo de credenciais da Aura), `.venv` com Python 3.11 e `python menu.py` executado na raiz, com login feito. Usar apenas dados fictícios. Conferência visual no console da Aura, aba **Query**.

## Conexão

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX5-01 | Conexão com o Aura | 9 → qualquer opção | `Conectando ao Neo4j...` e a operação segue | OK |
| EX5-02 | Restrições de unicidade | Primeira operação da execução | 5 restrições criadas (ou já existentes), sem erro | OK |

## Insert

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX5-03 | Inserir usuário | 9 → 1, com um endereço | `Usuário inserido no Neo4j` | OK |
| EX5-04 | CPF repetido | 9 → 1, CPF já cadastrado | `Já existe usuário com esse CPF.` | OK |
| EX5-05 | Grafo do usuário | Query: `MATCH (u:Usuario)-[r]->(e) RETURN u, r, e` | Nó Usuario ligado ao Endereco por MORA_EM | OK |
| EX5-06 | Inserir vendedor | 9 → 2, endereço do tipo `entrega` | `Vendedor inserido no Neo4j` | OK |
| EX5-07 | CPF/CNPJ repetido | 9 → 2, CPF/CNPJ já cadastrado | `Já existe vendedor com esse CPF/CNPJ.` | OK |
| EX5-08 | Tipo de endereço inválido | 9 → 2, tipo fora de comercial/entrega/cobranca | Recusa e pergunta de novo | OK |
| EX5-09 | Produto com vendedor inexistente | 9 → 3, CPF/CNPJ não cadastrado | `Vendedor não encontrado no Neo4j. Produto não cadastrado.` | OK |
| EX5-10 | Inserir produto | 9 → 3, vendedor existente | `Produto inserido no Neo4j` | OK |
| EX5-11 | Segundo produto na categoria | 9 → 3, mesma categoria, outro nome | Inserido, ligado ao mesmo nó Categoria | OK |
| EX5-12 | Produto repetido | 9 → 3, mesmo vendedor, categoria e nome | `Este vendedor já tem um produto com esse nome nessa categoria.` | OK |
| EX5-13 | Compra com usuário inexistente | 9 → 4, CPF não cadastrado | `Usuário não encontrado no Neo4j. Compra não cadastrada.` | OK |
| EX5-14 | Compra com vendedor inexistente | 9 → 4, CPF/CNPJ não cadastrado | `Vendedor não encontrado no Neo4j. Compra não cadastrada.` | OK |
| EX5-15 | Produto errado na compra | 9 → 4, nome de produto inexistente | `Produto não encontrado para esse vendedor.` e permite continuar | OK |
| EX5-16 | Inserir compra | 9 → 4, 2 produtos | `Compra inserida no Neo4j` com o total | OK |
| EX5-17 | Grafo da compra | Query: caminho Usuario → Compra → Produto ← Vendedor | Caminho completo exibido | OK |

## Search

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX5-18 | Usuário por CPF | 9 → 5 → 1 | Dados e endereços, sem a senha | OK |
| EX5-19 | Usuário por nome | 9 → 5 → 2, sem acento e em minúsculas | Encontra o usuário | OK |
| EX5-20 | Usuário inexistente | 9 → 5 → 1, CPF sem cadastro | `Nenhum usuário encontrado.` | OK |
| EX5-21 | Listar usuários | 9 → 5 → 3 | Todos os usuários e o total | OK |
| EX5-22 | Vendedor por CPF/CNPJ | 9 → 6 → 1 | Dados, endereços e quantidade de produtos | OK |
| EX5-23 | Vendedor por nome | 9 → 6 → 2, sem acento | Encontra o vendedor | OK |
| EX5-24 | Listar vendedores | 9 → 6 → 3 | Todos os vendedores e o total | OK |
| EX5-25 | Produto por nome | 9 → 7 → 1, sem acento | Encontra o produto | OK |
| EX5-26 | Produto por categoria | 9 → 7 → 2 | Lista os produtos da categoria | OK |
| EX5-27 | Categoria sem produtos | 9 → 7 → 2, categoria nunca usada | `Nenhum produto encontrado.` | OK |
| EX5-28 | Listar produtos | 9 → 7 → 3 | Todos os produtos e o total | OK |
| EX5-29 | Compra por comprador | 9 → 8 → 1 | Compras com itens, vendedores e total | OK |
| EX5-30 | Compra por vendedor | 9 → 8 → 2 | Só compras com produtos do vendedor | OK |
| EX5-31 | Compra sem resultado | 9 → 8 → 1, CPF sem compras | `Nenhuma compra encontrada.` | OK |
| EX5-32 | Listar compras | 9 → 8 → 3 | Todas as compras e o total | OK |
