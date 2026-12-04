# Casos de teste — EX4 (Cassandra / Astra DB)

Pré-condições: banco `mercadolivre` com status **Active** no Astra, `.env` preenchido, `.venv` com Python 3.11 e `python menu.py` executado na raiz, com login feito. Usar apenas dados fictícios.

## Conexão e estrutura

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-01 | Conexão com o Astra | Rodar `python teste_astra.py` | Mostra o keyspace e `Permissão para criar tabelas: OK` | OK |
| EX4-02 | Criar tipos e tabelas | Executar `criar_estrutura()` | 4 tipos e 4 tabelas com `OK` | OK |

## Insert

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-03 | Inserir usuário | 8 → 1, preencher os dados com um endereço | `Usuário inserido no Cassandra` | OK |
| EX4-04 | CPF repetido | 8 → 1, informar CPF já cadastrado | `Já existe usuário com esse CPF.` | OK |
| EX4-05 | Inserir vendedor | 8 → 2, endereço do tipo `entrega` | `Vendedor inserido no Cassandra` | OK |
| EX4-06 | CPF/CNPJ repetido | 8 → 2, informar CPF/CNPJ já cadastrado | `Já existe vendedor com esse CPF/CNPJ.` | OK |
| EX4-07 | Produto com vendedor inexistente | 8 → 3, informar CPF/CNPJ não cadastrado | `Vendedor não encontrado no Cassandra. Produto não cadastrado.` | OK |
| EX4-08 | Inserir produto | 8 → 3, vendedor existente | `Produto inserido no Cassandra` | OK |
| EX4-09 | Segundo produto na categoria | 8 → 3, mesma categoria, outro nome | Produto inserido | OK |
| EX4-10 | Produto repetido | 8 → 3, mesmo vendedor, categoria e nome | `Este vendedor já tem um produto com esse nome nessa categoria.` | OK |
| EX4-11 | Compra com usuário inexistente | 8 → 4, CPF não cadastrado no Cassandra | `Usuário não encontrado no Cassandra. Compra não cadastrada.` | OK |
| EX4-12 | Produto errado na compra | 8 → 4, nome de produto inexistente | `Produto não encontrado para esse vendedor.` e permite continuar | OK |
| EX4-13 | Inserir compra | 8 → 4, adicionar 2 produtos | `Compra inserida no Cassandra` com o total | OK |

## Update de Usuário

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-14 | Usuário inexistente | 8 → 5, CPF não cadastrado | `Usuário não encontrado no Cassandra.` | OK |
| EX4-15 | Alterar só o nome | 8 → 5, novo nome, Enter no restante, `N` nos endereços | Nome alterado, demais dados mantidos | OK |
| EX4-16 | Substituir endereços | 8 → 5, responder `S` e digitar os endereços | Endereços novos exibidos | OK |
| EX4-17 | E-mail inválido | 8 → 5, e-mail sem `@` | Recusa e pergunta de novo | OK |

## Search de Produto

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-18 | Buscar por categoria | 8 → 6, categoria, Enter no nome | Lista os produtos da categoria | OK |
| EX4-19 | Ignorar acentos e maiúsculas | 8 → 6, categoria e nome sem acento e com outra caixa | Encontra o produto | OK |
| EX4-20 | Categoria sem produtos | 8 → 6, categoria nunca usada | `Nenhum produto encontrado.` | OK |

## Delete de Compra

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-21 | CPF sem compras | 8 → 7, CPF sem compras | `Nenhuma compra encontrada para esse CPF.` | OK |
| EX4-22 | Cancelar na escolha | 8 → 7, Enter no número | `Operação cancelada.` | OK |
| EX4-23 | Número inválido | 8 → 7, número fora da lista | `Número inválido. Nada foi apagado.` | OK |
| EX4-24 | Cancelar na confirmação | 8 → 7, escolher e responder `N` | `Operação cancelada.` | OK |
| EX4-25 | Apagar compra | 8 → 7, escolher e responder `S` | `Compra apagada do Cassandra.` e lista com uma a menos | OK |

## Listagens

| ID | Caso | Passos | Resultado esperado | Status |
|---|---|---|---|---|
| EX4-26 | Listar usuários | 8 → 8 | Usuários sem a senha e o total | OK |
| EX4-27 | Listar vendedores | 8 → 9 | Vendedores sem a senha e o total | OK |
| EX4-28 | Listar produtos | 8 → 10 | Categoria, nome, valor, estoque e o total | OK |
| EX4-29 | Listar compras | 8 → 11 | Compras agrupadas por comprador (nome e CPF) e o total | OK |