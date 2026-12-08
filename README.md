# 📚 DSM – Desenvolvimento de Software Multiplataforma – FATEC/SJC

Atividades práticas **EX1** a **EX5** – Prof. Diogo Branquinho Ramos – Banco de Dados Não Relacional.

# 🛒 Mercado Livre em BDNR — Documentos, Chave-Valor e Colunar

REPOSITÓRIO ACADÊMICO · 3º sem DSM · Aplicação CRUD em linha de comando (Python, MongoDB, Redis, Cassandra e Neo4j) inspirada no modelo de marketplace do Mercado Livre: cadastro de usuários, vendedores, produtos e compras em banco não relacional, com validação de dados e senha hasheada.

- **EX1:** modelagem relacional e não relacional do Mercado Livre e de uma biblioteca, com pontos fortes e fracos de cada tipo de banco ([enunciado](docs/EX1.pdf)).
- **EX2:** CRUD das quatro entidades no MongoDB.
- **EX3:** itens do MongoDB (favoritos e endereços dos usuários) levados ao Redis, manipulados em um CRUD no próprio sistema e devolvidos ao MongoDB, mais um **login com sessão temporária** no Redis (`EXPIRE`).
- **EX4:** as quatro entidades no Cassandra (Astra DB): insert, update de usuário, search de produto, delete de compra e listagens.
- **EX5:** as quatro entidades no Neo4j (AuraDB), modeladas como grafo: insert e search em Usuário, Vendedor, Produto e Compra.

## 📋 Requisitos

- Python 3.11 (o `cassandra-driver` 3.30.1 não funciona com 3.12 ou superior)
- Um banco no Astra DB (Serverless non-vector), com o *secure connect bundle* e um token
- Uma instância AuraDB Free no Neo4j, com o arquivo de credenciais baixado na criação
- Conta no MongoDB Atlas, com um cluster criado
- Um banco Redis (Redis Cloud, plano gratuito) — o Redis Insight ajuda a visualizar as chaves
- Ambiente virtual (`.venv`) recomendado

## 🛠 Tecnologias

### ⚙️ Back-end (Linguagem e Bibliotecas)

<p align="left">
<a href="https://www.python.org" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/Python_3.11-3776AB?style=flat&logo=python&logoColor=white" alt="Python 3.11" height="25px">
</a>
<a href="https://pymongo.readthedocs.io" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/PyMongo-47A248?style=flat&logo=mongodb&logoColor=white" alt="PyMongo" height="25px">
</a>
<a href="https://redis-py.readthedocs.io" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/redis--py-DC382D?style=flat&logo=redis&logoColor=white" alt="redis-py" height="25px">
</a>
<a href="https://pypi.org/project/python-dotenv/" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/python--dotenv-ECD53F?style=flat" alt="python-dotenv" height="25px">
</a>
</p>

### 🗄 Banco de dados

<p align="left">
<a href="https://www.mongodb.com/atlas" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/MongoDB_Atlas-47A248?style=flat&logo=mongodb&logoColor=white" alt="MongoDB Atlas" height="25px">
</a>
<a href="https://redis.io/cloud/" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/Redis_Cloud-DC382D?style=flat&logo=redis&logoColor=white" alt="Redis Cloud" height="25px">
</a>
<a href="https://astra.datastax.com" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/Cassandra_(Astra_DB)-1287B1?style=flat&logo=apachecassandra&logoColor=white" alt="Cassandra (Astra DB)" height="25px">
</a>
<a href="https://neo4j.com/cloud/platform/aura-graph-database/" target="_blank" rel="noopener noreferrer">
<img src="https://img.shields.io/badge/Neo4j_AuraDB-4581C3?style=flat&logo=neo4j&logoColor=white" alt="Neo4j AuraDB" height="25px">
</a>
</p>

## 🚀 Como executar

```bash
py -3.11 -m venv .venv
source .venv/Scripts/activate      # Git Bash (Windows)
# .venv\Scripts\activate           # PowerShell/CMD (Windows)
pip install -r requirements.txt
cp .env.example .env               # preencha com as suas credenciais
python menu.py
```

Execute na raiz do projeto, a pasta que contém o `menu.py`. É necessário um arquivo `.env` na raiz (não versionado — ver `.env.example`):

```
# MongoDB
MONGO_URI=mongodb+srv://usuario:senha@seucluster.xxxxx.mongodb.net/?retryWrites=true&w=majority

# Redis Cloud
REDIS_HOST=seu-host.redis-cloud.com
REDIS_PORT=6379
REDIS_USERNAME=default
REDIS_PASSWORD=sua-senha

# Sessão de login (EX3)
SESSAO_TTL=1800              # segundos; use 7 na apresentação
SESSAO_RENOVAR=false
SESSAO_ESPERA_LOGIN=3
LOGIN_MOSTRAR_DICA=true

# Cassandra / Astra DB (EX4)
ASTRA_SCB_PATH=secrets/secure-connect-mercadolivre.zip
ASTRA_DB_TOKEN=seu-token
ASTRA_KEYSPACE=mercadolivre

# Neo4j AuraDB (EX5)
NEO4J_URI=neo4j+s://seu-id.databases.neo4j.io
NEO4J_USER=copie-do-arquivo-de-credenciais
NEO4J_PASSWORD=sua-senha
```

O *bundle* do Astra fica na pasta `secrets/`, que não é versionada. No plano gratuito, o banco hiberna após um período sem uso: antes de rodar, confira no painel se está **Active**.

No Neo4j, o `NEO4J_USER` deve ser copiado do **arquivo de credenciais** baixado na criação da instância: nas instâncias novas ele pode não ser `neo4j`. A senha não pode ser recuperada depois, então guarde o arquivo em `secrets/`. A instância gratuita também pausa após alguns dias sem uso: confira se está **Running**.

- O sistema **sempre pede login ao abrir**. Usuário e senha aparecem na tela como "colinha" (`admin` / `admin123`); para esconder, `LOGIN_MOSTRAR_DICA=false`.
- O menu roda continuamente no terminal até a opção "S" (sair) ser escolhida, e o logout apaga a sessão no Redis.
- O banco MongoDB é `mercadolivre_ex2`, criado automaticamente no cluster na primeira inserção (não precisa ser criado manualmente).
- Manual completo de instalação, uso e testes: [manual.md](manual.md).

## 🗂 Estrutura do projeto

```
bdnr-mercado-livre/
├── .env                (não versionado)
├── .env.example
├── requirements.txt
├── manual.md            manual de uso e testes
├── menu.py              menu principal (navegação, login e verificação de sessão)
├── app/
│   ├── __init__.py
│   ├── conexao.py       conexão compartilhada com o MongoDB
│   ├── validadores.py   validação de entradas (CPF, CNPJ, CEP, telefone etc.)
│   ├── usuario.py       CRUD de Usuario
│   ├── vendedor.py      CRUD de Vendedor
│   ├── produto.py       CRUD de Produto
│   ├── compra.py        CRUD de Compra
│   ├── cassandra_conexao.py  EX4: conexão tardia com o Astra DB
│   ├── cassandra_ml.py       EX4: tipos, tabelas e operações no Cassandra
│   ├── neo4j_conexao.py      EX5: conexão tardia com o AuraDB
│   ├── neo4j_ml.py           EX5: grafo, insert e search no Neo4j
│   ├── redis_sessao.py  EX3: conexão Redis, login com sessão (EXPIRE), sincronização Mongo ⇄ Redis
│   └── redis_crud.py    EX3: CRUD de favoritos e endereços no Redis
└── docs/
    ├── testes.md        casos de teste do EX2
    ├── testesEx3.md     casos de teste do EX3
    ├── testesEx4.md     casos de teste do EX4
    ├── testesEx5.md     casos de teste do EX5
    └── EX1.pdf ... EX5.pdf   enunciados
```

## 🌳 Estrutura de dependências dos módulos

```bash
menu.py ──┬──► app.usuario   ──► app.conexao (db) + app.validadores
          ├──► app.vendedor  ──► app.conexao (db) + app.validadores
          ├──► app.produto   ──► app.conexao (db) + app.validadores
          │                       └─► consulta app.conexao.db.vendedor (embute dados do vendedor no produto)
          ├──► app.compra    ──► app.conexao (db) + app.validadores
          │                       └─► consulta db.usuario, db.vendedor, db.produto (referencia e embute dados)
          ├──► app.redis_sessao ──► app.conexao (db) + Redis
          ├──► app.redis_crud   ──► app.redis_sessao (r, COLECAO) + Redis
          └──► app.cassandra_ml ──► app.cassandra_conexao + app.validadores (importado só na opção 8)
          └──► app.neo4j_ml     ──► app.neo4j_conexao + app.validadores (importado só na opção 9)
```

## 🖥 Estrutura do menu

```bash
Login (sessão temporária no Redis)
Menu Principal   → cada acesso a menu verifica a sessão e mostra "[Sessão] verificada em ..."
├── 1 - CRUD Usuário    → 1 Create · 2 Read · 3 Update · 4 Delete
├── 2 - CRUD Vendedor   → 1 Create · 2 Read · 3 Update · 4 Delete
├── 3 - CRUD Produto    → 1 Create · 2 Read · 3 Update · 4 Delete
├── 4 - CRUD Compra     → 1 Create · 2 Read · 3 Update · 4 Delete
├── 5 - Mongo → Redis   → copia favoritos e endereços de cada usuário para o Redis
├── 6 - Redis → Mongo   → devolve ao Mongo os itens (já editados)
├── 7 - CRUD Redis      → 1 Create · 2 Read · 3 Update · 4 Delete (favoritos e endereços)
├── 8 - Menu Cassandra  → 1-4 Insert (Usuário, Vendedor, Produto, Compra) · 5 Update Usuário
│                         6 Search Produto · 7 Delete Compra · 8-11 Listagens
├── 9 - Menu Neo4j      → 1-4 Insert (Usuário, Vendedor, Produto, Compra)
│                         5-8 Search (Usuário, Vendedor, Produto, Compra)
└── S - Sair
```

## 🔴 EX3 — Redis

### Fluxo do exercício

1. **Opção 5 (Mongo → Redis):** para cada usuário com `email`, grava no Redis duas chaves do tipo String com uma lista em JSON. O MongoDB não perde nada (a operação copia).
2. **Opção 7 (CRUD no Redis):** Create, Read, Update e Delete dos favoritos e endereços. O usuário é escolhido por nome, CPF ou e-mail.
3. **Opção 6 (Redis → Mongo):** lê as chaves já editadas e grava no documento do usuário; os favoritos voltam ao Mongo como `{id (ObjectId), nome, valor}`, com nome e valor relidos de `produto`. Chaves com JSON inválido, ids inválidos ou usuário inexistente são ignoradas com aviso.

### Chaves no Redis

| Chave | Conteúdo | TTL |
|---|---|---|
| `fav_<email>` | lista JSON de favoritos: `{"id": ..., "nome": ..., "valor": ...}` (nome e valor lidos de `produto`) | sem expiração |
| `end_<email>` | lista JSON de endereços (`logradouro`, `num`, `bairro`, `cidade`, `estado`, `cep`) | sem expiração |
| `sessao:ativa` | `{"usuario": ..., "token": ...}` da sessão de login | definido por `EXPIRE` (`SESSAO_TTL`) |

### Sessão com expiração

- O login (usuário e senha fixos no código, senha comparada por hash SHA-256) grava `sessao:ativa` com `SET` + `EXPIRE`, na mesma transação.
- Todo acesso a menu ou submenu verifica a chave no Redis e mostra `[Sessão] verificada em '<menu>': OK | usuário | expira em Ns`.
- Ao expirar, o sistema avisa na tela, faz logout e abre sozinho a tela de login após `SESSAO_ESPERA_LOGIN` segundos, sem fechar o programa. O que estava sendo digitado é descartado.

| Variável | Padrão | Significado |
|---|---|---|
| `SESSAO_TTL` | 1800 | Segundos de vida da sessão (7 na apresentação) |
| `SESSAO_RENOVAR` | false | `true` renova o tempo a cada acesso a menu |
| `SESSAO_ESPERA_LOGIN` | 3 | Segundos entre o aviso e a tela de login |
| `SESSAO_LOGOUT_AUTO` | true | `false` só percebe a expiração ao abrir um menu |
| `LOGIN_MOSTRAR_DICA` | true | Mostra a "colinha" de usuário e senha |

## 🔵 EX4 — Cassandra

Os dados do Cassandra são **independentes** do MongoDB: são cadastrados pela opção 8 e ficam no keyspace `mercadolivre`. A modelagem segue uma tabela por consulta.

| Tabela | Chave de partição | Chave de ordenação | Consulta |
|---|---|---|---|
| `usuario` | `cpf` | | usuário pelo CPF |
| `vendedor` | `cpf_cnpj` | | vendedor pelo CPF/CNPJ |
| `produto_por_categoria` | `categoria` | `nome`, `id` | produtos de uma categoria |
| `compra_por_usuario` | `cpf_usuario` | `id` (timeuuid, mais recente primeiro) | compras de um usuário |

- Tipos (UDTs): `endereco_usuario`, `endereco_vendedor`, `vendedor_resumo` e `item_compra`.
- A data da compra vem do próprio `id` (timeuuid).
- A busca de produto ignora acentos e maiúsculas: a comparação é feita no programa.
- Na compra, cada produto precisa ser do vendedor informado.
- Não há JOIN: o nome do comprador na lista de compras é juntado no programa.
- As listagens leem a tabela inteira, o que só é adequado para o volume do exercício.

## 🟢 EX5 — Neo4j

Os dados do Neo4j são **independentes** do MongoDB e do Cassandra: são cadastrados pela opção 9. As consultas são escritas em **Cypher**, a linguagem do Neo4j.

| Nó | Propriedades principais | Chave única |
|---|---|---|
| `Usuario` | cpf, nome, sobrenome, email, senha (hash) | cpf |
| `Vendedor` | cpf_cnpj, nome_fantasia, razao_social, telefone, email, senha (hash) | cpf_cnpj |
| `Produto` | id, nome, descricao, estoque, valor, fotos | id |
| `Categoria` | nome (sem acento, em minúsculas) | nome |
| `Compra` | id, data, status | id |
| `Endereco` | logradouro, bairro, cidade, estado, cep | |

```
(Usuario)-[:MORA_EM]->(Endereco)
(Vendedor)-[:ATUA_EM {tipo}]->(Endereco)
(Vendedor)-[:VENDE]->(Produto)-[:PERTENCE_A]->(Categoria)
(Usuario)-[:FEZ]->(Compra)-[:CONTEM {quantidade, preco_unitario}]->(Produto)
(Compra)-[:ENTREGUE_EM]->(Endereco)
```

- Restrições de unicidade (CPF, CPF/CNPJ e ids) criadas na primeira operação, de forma repetível: o próprio banco recusa chaves repetidas.
- O vendedor de uma compra não é gravado nela: aparece seguindo o caminho Compra → Produto ← Vendedor, no lugar de um JOIN.
- A compra é gravada em uma única consulta, e o endereço de entrega reaproveita o nó de endereço do usuário.
- A busca ignora acentos e maiúsculas: a comparação de nomes é feita no programa, e a categoria é gravada já normalizada.
- O valor do produto é guardado como número com duas casas, porque o Neo4j não tem tipo decimal.
- Conexão com o `certifi`: o Python de alguns Windows não reconhece a autoridade que assina o certificado da Aura, então o programa usa a lista de certificados do `certifi`.
- Para ver o grafo, no console da Aura (aba **Query**): `MATCH p=()-[]->() RETURN p LIMIT 50`.

## 🗃 Modelo de dados (MongoDB)

```
Usuario 1 ── * Compra (via usuario_id)
Vendedor 1 ── * Produto (dados do vendedor embutidos no produto)
Vendedor 1 ── * Compra (via vendedor_id)
Produto  1 ── * item dentro de Compra.produtos (produto_id referenciado, preço copiado no momento da compra)
Usuario  * ── * Produto (favoritos: lista de {id, nome, valor} no usuário)
```

`Produto.vendedor` é um subdocumento **embutido** (não uma referência), copiado do Vendedor no momento da criação do produto — decisão de modelagem que evita Join na leitura, ao custo de duplicação (se o vendedor mudar telefone, produtos já cadastrados não atualizam automaticamente).

`Compra.enderecoEntrega` também é embutido, copiado do endereço do Usuario no momento da compra — garante que o endereço da compra não muda se o usuário atualizar seu cadastro depois.

## 🔌 Coleções

### Usuario

| Campo | Tipo | Observação |
|---|---|---|
| `_id` | ObjectId | gerado automaticamente |
| `nome`, `sobrenome` | string | |
| `cpf` | string | 11 dígitos |
| `senha` | string | hash SHA-256 |
| `email` | string | usado como chave no Redis (`fav_<email>`, `end_<email>`) |
| `end` | array de objetos | `logradouro`, `num`, `bairro`, `cidade`, `estado`, `cep` |
| `favoritos` | array de objetos | `id` (ObjectId do produto), `nome`, `valor` |

### Vendedor

| Campo | Tipo | Observação |
|---|---|---|
| `_id` | ObjectId | gerado automaticamente |
| `nomeFantasiaVendedor`, `razaoSocialVendedor` | string | |
| `cpf_cnpjVendedor` | string | CPF (11 dígitos) ou CNPJ (14 caracteres, formato antigo numérico ou novo alfanumérico) |
| `senhaVendedor` | string | hash SHA-256 |
| `enderecoVendedor` | array de objetos | `tipo`, `logradouro`, `bairro`, `cidade`, `estado`, `cep` |
| `telefoneVendedor`, `emailVendedor` | string | |

### Produto

| Campo | Tipo | Observação |
|---|---|---|
| `_id` | ObjectId | gerado automaticamente |
| `nomeProduto`, `descricaoProduto`, `categoriaProduto` | string | |
| `estoqueProduto` | int | |
| `valorProduto` | float | |
| `fotoProduto` | array de string | URLs |
| `vendedor` | objeto embutido | `vendedor_id`, `nomefantasiaVendedor`, `razaosociaVendedor`, `cnpjVendedor`, `enderecoEnvioVendedor`, `telefoneVendedor`, `emailVendedor` |

### Compra

| Campo | Tipo | Observação |
|---|---|---|
| `_id` | ObjectId | gerado automaticamente |
| `dataCompras` | datetime | preenchida na criação |
| `statusCompras` | bool | `true` = ativa, `false` = cancelada |
| `enderecoEntrega` | objeto embutido | `logradouro`, `cidade` |
| `usuario_id`, `vendedor_id` | ObjectId | referências |
| `produtos` | array de objetos | `produto_id` (referência), `quantidade`, `precoUnitario` (Decimal128) |

## ✅ Validações (`app/validadores.py`)

| Função | Regra |
|---|---|
| `ler_texto` | apenas letras e espaços |
| `ler_numero` | apenas dígitos, tamanho opcionalmente fixo |
| `ler_cpf` | 11 dígitos |
| `ler_cpf_cnpj` / `cpf_cnpj_valido` | CPF: 11 dígitos. CNPJ: 14 caracteres (12 alfanuméricos + 2 dígitos verificadores), aceitando o novo padrão alfanumérico da Receita Federal (vigente desde jul/2026) |
| `ler_cep` | 8 dígitos |
| `ler_telefone` | apenas dígitos |
| `ler_logradouro` | não vazio, contém ao menos uma letra |
| `ler_sim_nao` | apenas "S" ou "N" |

## ⚠️ Tratamento de erros

| Situação | Comportamento |
|---|---|
| Vendedor não encontrado ao cadastrar Produto | Mensagem e cancela o cadastro |
| Usuário ou Vendedor não encontrado ao cadastrar Compra | Mensagem e cancela o cadastro |
| Usuário sem endereço cadastrado ao cadastrar Compra | Mensagem e cancela o cadastro |
| Produto não encontrado ao adicionar item à Compra | Mensagem, permite tentar outro nome |
| Registro não encontrado em Update (Usuario, Vendedor, Produto, Compra) | Mensagem "não encontrado", operação cancelada sem gravar |
| Entrada inválida (CPF, CNPJ, CEP, telefone, texto) | Repete a pergunta até receber um valor válido |
| Login inválido | Mensagem e pergunta "Tentar de novo (S/N)?" |
| Sessão expirada | Aviso, logout e retorno automático ao login |
| Chave do Redis com JSON inválido (opções 6 e 7) | A chave é ignorada com aviso, sem alterar o MongoDB |
| Usuário do Redis inexistente no Mongo (opção 6) | Aviso, e nenhum usuário é criado |

## 🧪 Testes

Os testes foram executados manualmente contra o menu em execução, uma ação por vez, conferindo a saída no terminal, o estado dos documentos no MongoDB Compass e as chaves no Redis Insight. Os roteiros completos estão em [testes.md](/docs/testes.md) (EX2) e [testesEx3.md](/docs/testesEx3.md) (EX3) e [testesEx4.md](/docs/testesEx4.md) (EX4) e [testesEx5.md](/docs/testesEx5.md) (EX5).

## 💾 Persistência de dados

Os dados ficam no **MongoDB Atlas**, no banco `mercadolivre_ex2` — persistentes entre execuções (diferente de um banco em memória). As coleções e o banco são criados automaticamente na primeira inserção de cada uma. No **Redis** ficam as cópias de trabalho de favoritos e endereços (sem expiração) e a sessão de login (com expiração).

## 🎯 Conceitos aplicados

- Python 3 e Programação Estruturada
- MongoDB (modelagem não relacional): embutimento vs. referência, decisão de modelagem por caso de uso
- PyMongo: `insert_one`, `find`, `find_one`, `update_one` com `$set`, `delete_one`
- Cassandra (colunar): modelagem por consulta, chaves de partição e ordenação, UDTs, timeuuid
- Neo4j (grafos): nós, relações e propriedades, Cypher (`MATCH`, `CREATE`, `MERGE`, `OPTIONAL MATCH`, `collect`), parâmetros e restrições de unicidade
- Redis (chave-valor): `SET`, `GET`, `EXPIRE`, `PTTL`, `DEL`, `EXISTS`, `SCAN`, transação (`MULTI/EXEC`) com `pipeline`
- Sincronização entre bancos diferentes, convertendo `ObjectId` ⇄ texto
- Autenticação com sessão temporária e expiração controlada pelo Redis
- Hashing de senha com `hashlib.sha256`
- Validação de entrada e tratamento de exceções (`try/except`, laços de repetição até entrada válida)
- Variáveis de ambiente com `python-dotenv`, separando credenciais do código
- Modularização em pacote Python (`app/`), separando conexão, validação e cada entidade