"""EX4: Mercado Livre no Cassandra (Astra DB).

Modelagem: uma tabela por consulta. Estes dados são independentes do MongoDB.
"""
from app.cassandra_conexao import obter_sessao

# Tipos (UDTs). Precisam existir antes das tabelas que os usam.
TIPOS = {
    "endereco_usuario": """
        CREATE TYPE IF NOT EXISTS endereco_usuario (
            logradouro text, num text, bairro text,
            cidade text, estado text, cep text
        )""",
    "endereco_vendedor": """
        CREATE TYPE IF NOT EXISTS endereco_vendedor (
            tipo text, logradouro text, bairro text,
            cidade text, estado text, cep text
        )""",
    "vendedor_resumo": """
        CREATE TYPE IF NOT EXISTS vendedor_resumo (
            cpf_cnpj text, nome_fantasia text, telefone text,
            email text, endereco_envio text
        )""",
    "item_compra": """
        CREATE TYPE IF NOT EXISTS item_compra (
            produto_id uuid, nome text,
            quantidade int, preco_unitario decimal
        )""",
}

TABELAS = {
    # consulta: usuário pelo CPF
    "usuario": """
        CREATE TABLE IF NOT EXISTS usuario (
            cpf text PRIMARY KEY,
            nome text,
            sobrenome text,
            email text,
            senha text,
            enderecos list<frozen<endereco_usuario>>
        )""",
    # consulta: vendedor pelo CPF/CNPJ
    "vendedor": """
        CREATE TABLE IF NOT EXISTS vendedor (
            cpf_cnpj text PRIMARY KEY,
            nome_fantasia text,
            razao_social text,
            senha text,
            telefone text,
            email text,
            enderecos list<frozen<endereco_vendedor>>
        )""",
    # consulta: produtos de uma categoria (e, opcionalmente, pelo nome)
    "produto_por_categoria": """
        CREATE TABLE IF NOT EXISTS produto_por_categoria (
            categoria text,
            nome text,
            id uuid,
            descricao text,
            estoque int,
            valor decimal,
            fotos list<text>,
            vendedor frozen<vendedor_resumo>,
            PRIMARY KEY ((categoria), nome, id)
        )""",
    # consulta: compras de um usuário, da mais recente para a mais antiga
    "compra_por_usuario": """
        CREATE TABLE IF NOT EXISTS compra_por_usuario (
            cpf_usuario text,
            id timeuuid,
            status boolean,
            endereco_entrega frozen<endereco_usuario>,
            cpf_cnpj_vendedor text,
            itens list<frozen<item_compra>>,
            PRIMARY KEY ((cpf_usuario), id)
        ) WITH CLUSTERING ORDER BY (id DESC)""",
}


def criar_estrutura():
    """Cria os tipos e as tabelas que ainda não existirem. Devolve True se deu certo."""
    sessao = obter_sessao()
    if sessao is None:
        return False
    for rotulo, comandos in (("Tipo", TIPOS), ("Tabela", TABELAS)):
        for nome, cql in comandos.items():
            sessao.execute(cql)
            print(f"{rotulo} {nome}: OK")
    return True
