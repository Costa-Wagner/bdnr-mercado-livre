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
