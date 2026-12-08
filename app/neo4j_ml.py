"""EX5: Mercado Livre no Neo4j (AuraDB).

Modelo de grafo (dados independentes do MongoDB e do Cassandra):
  (Usuario)-[:MORA_EM]->(Endereco)
  (Vendedor)-[:ATUA_EM {tipo}]->(Endereco)
  (Vendedor)-[:VENDE]->(Produto)-[:PERTENCE_A]->(Categoria)
  (Usuario)-[:FEZ]->(Compra)-[:CONTEM {quantidade, preco_unitario}]->(Produto)
  (Compra)-[:ENTREGUE_EM]->(Endereco)
"""
import hashlib
import re
import unicodedata
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from neo4j.exceptions import ConstraintError

from app.neo4j_conexao import obter_driver
from app.validadores import (ler_texto, ler_cpf, ler_cpf_cnpj, ler_logradouro, ler_cep,
                             ler_telefone, ler_sim_nao)

# Restrições de unicidade: o próprio banco recusa chaves repetidas.
RESTRICOES = [
    "CREATE CONSTRAINT usuario_cpf IF NOT EXISTS FOR (n:Usuario) REQUIRE n.cpf IS UNIQUE",
    "CREATE CONSTRAINT vendedor_cpf_cnpj IF NOT EXISTS FOR (n:Vendedor) REQUIRE n.cpf_cnpj IS UNIQUE",
    "CREATE CONSTRAINT produto_id IF NOT EXISTS FOR (n:Produto) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT categoria_nome IF NOT EXISTS FOR (n:Categoria) REQUIRE n.nome IS UNIQUE",
    "CREATE CONSTRAINT compra_id IF NOT EXISTS FOR (n:Compra) REQUIRE n.id IS UNIQUE",
]
_estrutura_ok = False


def _driver():
    """Driver conectado, com as restrições criadas (uma vez por execução). None se falhar."""
    global _estrutura_ok
    driver = obter_driver()
    if driver is None:
        return None
    if not _estrutura_ok:
        for cypher in RESTRICOES:
            driver.execute_query(cypher)
        _estrutura_ok = True
    return driver


# ================== USUÁRIO ==================
def _ler_email(msg):
    while True:
        email = input(msg).strip().lower()
        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return email
        print("E-mail inválido. Exemplo: paola.silva@teste.com")


def _ler_enderecos_usuario():
    enderecos = []
    key = "S"
    while key != "N":
        enderecos.append({
            "logradouro": ler_logradouro("Logradouro: "),
            "num": input("Núm: ").strip(),
            "bairro": ler_texto("Bairro: "),
            "cidade": ler_texto("Cidade: "),
            "estado": ler_texto("Estado (sigla): "),
            "cep": ler_cep("CEP: "),
        })
        key = ler_sim_nao("Deseja cadastrar um novo endereço (S/N)? ")
    return enderecos


#INSERT
def insert_usuario():
    driver = _driver()
    if driver is None:
        return
    print("\nInserindo um novo usuário no Neo4j")

    cpf = ler_cpf("CPF: ")
    existe = driver.execute_query("MATCH (u:Usuario {cpf: $cpf}) RETURN u.cpf", cpf=cpf)
    if existe.records:
        print("Já existe usuário com esse CPF.")
        return

    nome = ler_texto("Nome: ")
    sobrenome = ler_texto("Sobrenome: ")
    senha = hashlib.sha256(input("Senha: ").encode()).hexdigest()
    email = _ler_email("E-mail: ")
    enderecos = _ler_enderecos_usuario()

    try:
        driver.execute_query(
            "CREATE (u:Usuario {cpf: $cpf, nome: $nome, sobrenome: $sobrenome, "
            "email: $email, senha: $senha}) "
            "WITH u UNWIND $enderecos AS e "
            "CREATE (u)-[:MORA_EM]->(:Endereco {logradouro: e.logradouro, num: e.num, "
            "bairro: e.bairro, cidade: e.cidade, estado: e.estado, cep: e.cep})",
            cpf=cpf, nome=nome, sobrenome=sobrenome, email=email, senha=senha,
            enderecos=enderecos)
    except ConstraintError:
        print("Já existe usuário com esse CPF. Nada foi gravado.")
        return
    print(f"Usuário inserido no Neo4j (CPF {cpf}).")


# ================== VENDEDOR ==================
def _ler_tipo_endereco(msg):
    while True:
        tipo = input(msg).strip().lower()
        if tipo in ("comercial", "entrega", "cobranca"):
            return tipo
        print("Tipo inválido. Digite comercial, entrega ou cobranca.")


#INSERT
def insert_vendedor():
    driver = _driver()
    if driver is None:
        return
    print("\nInserindo um novo vendedor no Neo4j")

    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ: ")
    existe = driver.execute_query(
        "MATCH (v:Vendedor {cpf_cnpj: $cpf_cnpj}) RETURN v.cpf_cnpj", cpf_cnpj=cpf_cnpj)
    if existe.records:
        print("Já existe vendedor com esse CPF/CNPJ.")
        return

    nome_fantasia = input("Nome Fantasia: ").strip()
    razao_social = input("Razão Social: ").strip()
    senha = hashlib.sha256(input("Senha: ").encode()).hexdigest()
    telefone = ler_telefone("Telefone: ")
    email = _ler_email("E-mail: ")

    enderecos = []
    key = "S"
    while key != "N":
        enderecos.append({
            "tipo": _ler_tipo_endereco("Tipo (comercial/entrega/cobranca): "),
            "logradouro": ler_logradouro("Logradouro: "),
            "bairro": ler_texto("Bairro: "),
            "cidade": ler_texto("Cidade: "),
            "estado": ler_texto("Estado (sigla): "),
            "cep": ler_cep("CEP: "),
        })
        key = ler_sim_nao("Deseja cadastrar um novo endereço (S/N)? ")

    try:
        driver.execute_query(
            "CREATE (v:Vendedor {cpf_cnpj: $cpf_cnpj, nome_fantasia: $nome_fantasia, "
            "razao_social: $razao_social, senha: $senha, telefone: $telefone, "
            "email: $email}) "
            "WITH v UNWIND $enderecos AS e "
            "CREATE (v)-[:ATUA_EM {tipo: e.tipo}]->(:Endereco {logradouro: e.logradouro, "
            "bairro: e.bairro, cidade: e.cidade, estado: e.estado, cep: e.cep})",
            cpf_cnpj=cpf_cnpj, nome_fantasia=nome_fantasia, razao_social=razao_social,
            senha=senha, telefone=telefone, email=email, enderecos=enderecos)
    except ConstraintError:
        print("Já existe vendedor com esse CPF/CNPJ. Nada foi gravado.")
        return
    print(f"Vendedor inserido no Neo4j (CPF/CNPJ {cpf_cnpj}).")


# ================== PRODUTO ==================
def _normalizar(texto):
    """Para comparar textos ignorando maiúsculas, acentos e espaços sobrando."""
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    sem_acento = "".join(c for c in decomposto if not unicodedata.combining(c))
    return " ".join(sem_acento.split())


def _ler_obrigatorio(msg):
    while True:
        valor = input(msg).strip()
        if valor:
            return valor
        print("Campo obrigatório.")


def _ler_estoque(msg):
    while True:
        valor = input(msg).strip()
        if valor.isdecimal():
            return int(valor)
        print("Estoque inválido! Digite um número inteiro maior ou igual a zero.")


def _ler_valor(msg):
    """Aceita vírgula ou ponto. Guardado como número com 2 casas (o Neo4j não tem Decimal)."""
    while True:
        try:
            valor = Decimal(input(msg).strip().replace(",", "."))
            if valor.is_finite() and valor >= 0:
                return float(round(valor, 2))
        except InvalidOperation:
            pass
        print("Valor inválido! Exemplo: 149,90")


#INSERT
def insert_produto():
    driver = _driver()
    if driver is None:
        return
    print("\nInserindo um novo produto no Neo4j")

    # o vendedor é conferido antes, para não perder o que já foi digitado
    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ do Vendedor deste produto: ")
    vendedor = driver.execute_query(
        "MATCH (v:Vendedor {cpf_cnpj: $cpf_cnpj}) RETURN v.nome_fantasia AS nome",
        cpf_cnpj=cpf_cnpj)
    if not vendedor.records:
        print("Vendedor não encontrado no Neo4j. Produto não cadastrado.")
        return

    # a categoria vira um nó; o nome é gravado sem acento e em minúsculas
    categoria = _normalizar(ler_texto("Categoria: "))
    nome = _ler_obrigatorio("Nome do Produto: ")
    do_vendedor = driver.execute_query(
        "MATCH (:Vendedor {cpf_cnpj: $cpf_cnpj})-[:VENDE]->(p:Produto)"
        "-[:PERTENCE_A]->(:Categoria {nome: $categoria}) RETURN p.nome AS nome",
        cpf_cnpj=cpf_cnpj, categoria=categoria)
    if any(_normalizar(r["nome"]) == _normalizar(nome) for r in do_vendedor.records):
        print("Este vendedor já tem um produto com esse nome nessa categoria.")
        return

    descricao = input("Descrição: ").strip()
    estoque = _ler_estoque("Estoque: ")
    valor = _ler_valor("Valor: ")
    fotos = []
    key = "S"
    while key != "N":
        fotos.append(input("URL da Foto: ").strip())
        key = ler_sim_nao("Deseja cadastrar outra foto (S/N)? ")

    produto_id = str(uuid.uuid4())
    driver.execute_query(
        "MATCH (v:Vendedor {cpf_cnpj: $cpf_cnpj}) "
        "MERGE (c:Categoria {nome: $categoria}) "
        "CREATE (p:Produto {id: $id, nome: $nome, descricao: $descricao, "
        "estoque: $estoque, valor: $valor, fotos: $fotos}) "
        "CREATE (v)-[:VENDE]->(p) "
        "CREATE (p)-[:PERTENCE_A]->(c)",
        cpf_cnpj=cpf_cnpj, categoria=categoria, id=produto_id, nome=nome,
        descricao=descricao, estoque=estoque, valor=valor, fotos=fotos)
    print(f"Produto inserido no Neo4j (id {produto_id}).")


# ================== COMPRA ==================
def _ler_quantidade(msg):
    while True:
        valor = input(msg).strip()
        if valor.isdecimal() and int(valor) > 0:
            return int(valor)
        print("Quantidade inválida! Digite um número inteiro maior que zero.")


def _escolher_endereco(enderecos):
    """enderecos: registros com eid (id interno do nó), logradouro e cidade."""
    if len(enderecos) == 1:
        return enderecos[0]["eid"]
    print("Endereços cadastrados:")
    for i, e in enumerate(enderecos):
        print(i, "-", e["logradouro"], ",", e["cidade"])
    while True:
        escolha = input("Escolha o número do endereço de entrega: ").strip()
        if escolha.isdecimal() and int(escolha) < len(enderecos):
            return enderecos[int(escolha)]["eid"]
        print("Número inválido.")


#INSERT
def insert_compra():
    driver = _driver()
    if driver is None:
        return
    print("\nInserindo uma nova compra no Neo4j")

    cpf = ler_cpf("CPF do Usuário: ")
    usuario = driver.execute_query(
        "MATCH (u:Usuario {cpf: $cpf}) "
        "OPTIONAL MATCH (u)-[:MORA_EM]->(e:Endereco) "
        "RETURN elementId(e) AS eid, e.logradouro AS logradouro, e.cidade AS cidade",
        cpf=cpf)
    if not usuario.records:
        print("Usuário não encontrado no Neo4j. Compra não cadastrada.")
        return
    enderecos = [r for r in usuario.records if r["eid"] is not None]
    if not enderecos:
        print("Usuário não possui endereço cadastrado. Compra não cadastrada.")
        return

    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ do Vendedor: ")
    if not driver.execute_query(
            "MATCH (v:Vendedor {cpf_cnpj: $cpf_cnpj}) RETURN v.cpf_cnpj",
            cpf_cnpj=cpf_cnpj).records:
        print("Vendedor não encontrado no Neo4j. Compra não cadastrada.")
        return

    endereco_id = _escolher_endereco(enderecos)

    itens = {}  # id do produto -> item (o mesmo produto repetido soma a quantidade)
    key = "S"
    while key != "N":
        categoria = _normalizar(ler_texto("Categoria do Produto: "))
        nome = _ler_obrigatorio("Nome do Produto: ")
        candidatos = driver.execute_query(
            "MATCH (:Vendedor {cpf_cnpj: $cpf_cnpj})-[:VENDE]->(p:Produto)"
            "-[:PERTENCE_A]->(:Categoria {nome: $categoria}) "
            "RETURN p.id AS id, p.nome AS nome, p.valor AS valor",
            cpf_cnpj=cpf_cnpj, categoria=categoria).records
        produto = next((p for p in candidatos
                        if _normalizar(p["nome"]) == _normalizar(nome)), None)
        if produto is None:
            print("Produto não encontrado para esse vendedor.")
        else:
            quantidade = _ler_quantidade("Quantidade: ")
            item = itens.setdefault(produto["id"], {
                "produto_id": produto["id"], "nome": produto["nome"],
                "quantidade": 0, "preco_unitario": produto["valor"]})
            item["quantidade"] += quantidade
        key = ler_sim_nao("Deseja adicionar outro produto (S/N)? ")

    if not itens:
        print("Nenhum produto adicionado. Compra não cadastrada.")
        return

    compra_id = str(uuid.uuid4())
    driver.execute_query(
        "MATCH (u:Usuario {cpf: $cpf}) "
        "MATCH (e:Endereco) WHERE elementId(e) = $endereco_id "
        "CREATE (c:Compra {id: $id, data: datetime(), status: true}) "
        "CREATE (u)-[:FEZ]->(c) "
        "CREATE (c)-[:ENTREGUE_EM]->(e) "
        "WITH c UNWIND $itens AS i "
        "MATCH (p:Produto {id: i.produto_id}) "
        "CREATE (c)-[:CONTEM {quantidade: i.quantidade, preco_unitario: i.preco_unitario}]->(p)",
        cpf=cpf, endereco_id=endereco_id, id=compra_id, itens=list(itens.values()))
    total = sum(i["quantidade"] * i["preco_unitario"] for i in itens.values())
    print(f"Compra inserida no Neo4j (id {compra_id}). Total: R$ {total:.2f}")


# ================== SEARCH ==================
# A senha nunca é consultada.
def _ler_modo_busca(opcoes):
    """opcoes: texto do menu, ex.: '1-CPF  2-Nome  3-Listar todos'."""
    while True:
        modo = input(f"Buscar por ({opcoes}): ").strip()
        if modo in ("1", "2", "3"):
            return modo
        print("Opção inválida.")


def _mostrar_usuario(u):
    print(f"\n{u['nome']} {u['sobrenome']} | CPF: {u['cpf']} | E-mail: {u['email']}")
    for e in u["enderecos"]:
        print(f"  Endereço: {e['logradouro']}, {e['num']} - {e['bairro']} - "
              f"{e['cidade']}/{e['estado']} - CEP {e['cep']}")


#SEARCH
def search_usuario():
    driver = _driver()
    if driver is None:
        return
    print("\nBuscando usuários no Neo4j")

    modo = _ler_modo_busca("1-CPF  2-Nome  3-Listar todos")
    cypher = ("MATCH (u:Usuario) {filtro} "
              "OPTIONAL MATCH (u)-[:MORA_EM]->(e:Endereco) "
              "RETURN u.cpf AS cpf, u.nome AS nome, u.sobrenome AS sobrenome, "
              "u.email AS email, collect(e{{.*}}) AS enderecos")
    if modo == "1":
        usuarios = driver.execute_query(
            cypher.format(filtro="WHERE u.cpf = $cpf"), cpf=ler_cpf("CPF: ")).records
    else:
        usuarios = driver.execute_query(cypher.format(filtro="")).records
        if modo == "2":
            # comparação feita aqui, para ignorar acentos e maiúsculas
            trecho = _normalizar(_ler_obrigatorio("Nome (ou parte dele): "))
            usuarios = [u for u in usuarios
                        if trecho in _normalizar(f"{u['nome']} {u['sobrenome']}")]

    if not usuarios:
        print("Nenhum usuário encontrado.")
        return
    for u in sorted(usuarios, key=lambda u: _normalizar(f"{u['nome']} {u['sobrenome']}")):
        _mostrar_usuario(u)
    print(f"\n{len(usuarios)} usuário(s) encontrado(s).")


def _mostrar_vendedor(v):
    print(f"\n{v['nome_fantasia']} ({v['razao_social']}) | CPF/CNPJ: {v['cpf_cnpj']}")
    print(f"  Telefone: {v['telefone']} | E-mail: {v['email']} | Produtos: {v['produtos']}")
    for e in v["enderecos"]:
        print(f"  Endereço ({e['tipo']}): {e['logradouro']} - {e['bairro']} - "
              f"{e['cidade']}/{e['estado']} - CEP {e['cep']}")


#SEARCH
def search_vendedor():
    driver = _driver()
    if driver is None:
        return
    print("\nBuscando vendedores no Neo4j")

    modo = _ler_modo_busca("1-CPF/CNPJ  2-Nome  3-Listar todos")
    cypher = ("MATCH (v:Vendedor) __FILTRO__ "
              "OPTIONAL MATCH (v)-[a:ATUA_EM]->(e:Endereco) "
              "WITH v, collect(e{.*, tipo: a.tipo}) AS enderecos "
              "OPTIONAL MATCH (v)-[:VENDE]->(p:Produto) "
              "RETURN v.cpf_cnpj AS cpf_cnpj, v.nome_fantasia AS nome_fantasia, "
              "v.razao_social AS razao_social, v.telefone AS telefone, v.email AS email, "
              "enderecos, count(p) AS produtos")
    if modo == "1":
        vendedores = driver.execute_query(
            cypher.replace("__FILTRO__", "WHERE v.cpf_cnpj = $cpf_cnpj"),
            cpf_cnpj=ler_cpf_cnpj("CPF/CNPJ: ")).records
    else:
        vendedores = driver.execute_query(cypher.replace("__FILTRO__", "")).records
        if modo == "2":
            # comparação feita aqui, para ignorar acentos e maiúsculas
            trecho = _normalizar(_ler_obrigatorio("Nome fantasia ou razão social (ou parte): "))
            vendedores = [v for v in vendedores
                          if trecho in _normalizar(f"{v['nome_fantasia']} {v['razao_social']}")]

    if not vendedores:
        print("Nenhum vendedor encontrado.")
        return
    for v in sorted(vendedores, key=lambda v: _normalizar(v["nome_fantasia"] or "")):
        _mostrar_vendedor(v)
    print(f"\n{len(vendedores)} vendedor(es) encontrado(s).")


def _mostrar_produto(p):
    print(f"\n{p['nome']} | R$ {p['valor']:.2f} | estoque: {p['estoque']} | "
          f"categoria: {p['categoria']}")
    print(f"  Descrição: {p['descricao']}")
    print(f"  Fotos: {', '.join(p['fotos'] or [])}")
    print(f"  Vendedor: {p['vendedor']} (CPF/CNPJ {p['cpf_cnpj']})")


#SEARCH
def search_produto():
    driver = _driver()
    if driver is None:
        return
    print("\nBuscando produtos no Neo4j")

    modo = _ler_modo_busca("1-Nome  2-Categoria  3-Listar todos")
    cypher = ("MATCH (v:Vendedor)-[:VENDE]->(p:Produto)-[:PERTENCE_A]->(c:Categoria) "
              "__FILTRO__ "
              "RETURN p.id AS id, p.nome AS nome, p.descricao AS descricao, "
              "p.estoque AS estoque, p.valor AS valor, p.fotos AS fotos, "
              "c.nome AS categoria, v.nome_fantasia AS vendedor, v.cpf_cnpj AS cpf_cnpj")
    if modo == "2":
        # a categoria é gravada normalizada: basta normalizar o que foi digitado
        categoria = _normalizar(ler_texto("Categoria: "))
        produtos = driver.execute_query(
            cypher.replace("__FILTRO__", "WHERE c.nome = $categoria"),
            categoria=categoria).records
    else:
        produtos = driver.execute_query(cypher.replace("__FILTRO__", "")).records
        if modo == "1":
            # comparação feita aqui, para ignorar acentos e maiúsculas
            trecho = _normalizar(_ler_obrigatorio("Nome do produto (ou parte dele): "))
            produtos = [p for p in produtos if trecho in _normalizar(p["nome"])]

    if not produtos:
        print("Nenhum produto encontrado.")
        return
    for p in sorted(produtos, key=lambda p: (_normalizar(p["categoria"]), _normalizar(p["nome"]))):
        _mostrar_produto(p)
    print(f"\n{len(produtos)} produto(s) encontrado(s).")


def _data_local(texto):
    """A data é gravada pelo servidor em UTC (ex.: 2026-12-08T11:02:33Z): mostra no horário local."""
    try:
        momento = datetime.strptime(texto[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        return momento.astimezone().strftime("%d/%m/%Y %H:%M:%S")
    except ValueError:
        return texto


def _mostrar_compra(c):
    total = sum(i["quantidade"] * i["preco"] for i in c["itens"])
    print(f"\n{_data_local(c['data'])} | Comprador: {c['nome']} {c['sobrenome']} "
          f"(CPF {c['cpf']}) | Total: R$ {total:.2f}")
    print(f"  Entrega: {c['logradouro']}, {c['cidade']}")
    for i in c["itens"]:
        print(f"  {i['quantidade']}x {i['produto']} | R$ {i['preco']:.2f} | vendedor: {i['vendedor']}")


#SEARCH
def search_compra():
    driver = _driver()
    if driver is None:
        return
    print("\nBuscando compras no Neo4j")

    modo = _ler_modo_busca("1-CPF do comprador  2-CPF/CNPJ do vendedor  3-Listar todas")
    cypher = ("MATCH (u:Usuario)-[:FEZ]->(c:Compra) __FILTRO__ "
              "OPTIONAL MATCH (c)-[:ENTREGUE_EM]->(e:Endereco) "
              "MATCH (c)-[ct:CONTEM]->(p:Produto)<-[:VENDE]-(v:Vendedor) "
              "RETURN c.id AS id, toString(c.data) AS data, u.nome AS nome, "
              "u.sobrenome AS sobrenome, u.cpf AS cpf, e.logradouro AS logradouro, "
              "e.cidade AS cidade, "
              "collect({produto: p.nome, quantidade: ct.quantidade, "
              "preco: ct.preco_unitario, vendedor: v.nome_fantasia}) AS itens")
    if modo == "1":
        compras = driver.execute_query(
            cypher.replace("__FILTRO__", "WHERE u.cpf = $cpf"), cpf=ler_cpf("CPF: ")).records
    elif modo == "2":
        compras = driver.execute_query(
            cypher.replace(
                "__FILTRO__",
                "WHERE EXISTS { (c)-[:CONTEM]->(:Produto)<-[:VENDE]-(:Vendedor {cpf_cnpj: $cpf_cnpj}) }"),
            cpf_cnpj=ler_cpf_cnpj("CPF/CNPJ do vendedor: ")).records
    else:
        compras = driver.execute_query(cypher.replace("__FILTRO__", "")).records

    if not compras:
        print("Nenhuma compra encontrada.")
        return
    for c in sorted(compras, key=lambda c: c["data"], reverse=True):
        _mostrar_compra(c)
    print(f"\n{len(compras)} compra(s) encontrada(s).")
