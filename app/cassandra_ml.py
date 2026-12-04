"""EX4: Mercado Livre no Cassandra (Astra DB).

Modelagem: uma tabela por consulta. Estes dados são independentes do MongoDB.
"""
import hashlib
import re
import unicodedata
import uuid
from collections import namedtuple
from datetime import datetime
from decimal import Decimal, InvalidOperation

from app.cassandra_conexao import obter_sessao
from app.validadores import (ler_texto, ler_cpf, ler_cpf_cnpj, ler_logradouro, ler_cep,
                             ler_telefone, ler_sim_nao)

# Valor do UDT endereco_usuario: os campos seguem a mesma ordem do tipo no banco.
EnderecoUsuario = namedtuple("EnderecoUsuario", "logradouro num bairro cidade estado cep")
EnderecoVendedor = namedtuple("EnderecoVendedor", "tipo logradouro bairro cidade estado cep")
VendedorResumo = namedtuple("VendedorResumo", "cpf_cnpj nome_fantasia telefone email endereco_envio")
ItemCompra = namedtuple("ItemCompra", "produto_id nome quantidade preco_unitario")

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
        enderecos.append(EnderecoUsuario(
            logradouro=ler_logradouro("Logradouro: "),
            num=input("Núm: ").strip(),
            bairro=ler_texto("Bairro: "),
            cidade=ler_texto("Cidade: "),
            estado=ler_texto("Estado (sigla): "),
            cep=ler_cep("CEP: "),
        ))
        key = ler_sim_nao("Deseja cadastrar um novo endereço (S/N)? ")
    return enderecos


#INSERT
def insert_usuario():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nInserindo um novo usuário no Cassandra")

    cpf = ler_cpf("CPF: ")
    # no Cassandra o INSERT sobrescreve a mesma chave, por isso conferimos antes
    consulta = sessao.prepare("SELECT cpf FROM usuario WHERE cpf = ?")
    if sessao.execute(consulta, (cpf,)).one():
        print("Já existe usuário com esse CPF.")
        return

    nome = ler_texto("Nome: ")
    sobrenome = ler_texto("Sobrenome: ")
    senha = hashlib.sha256(input("Senha: ").encode()).hexdigest()
    email = _ler_email("E-mail: ")

    enderecos = _ler_enderecos_usuario()

    comando = sessao.prepare(
        "INSERT INTO usuario (cpf, nome, sobrenome, email, senha, enderecos) "
        "VALUES (?, ?, ?, ?, ?, ?) IF NOT EXISTS")
    resultado = sessao.execute(comando, (cpf, nome, sobrenome, email, senha, enderecos))
    if resultado.was_applied:
        print(f"Usuário inserido no Cassandra (CPF {cpf}).")
    else:
        print("Já existe usuário com esse CPF. Nada foi gravado.")


#UPDATE
def _mostrar_usuario(u):
    print(f"Nome: {u.nome} {u.sobrenome} | CPF: {u.cpf} | E-mail: {u.email}")
    for e in u.enderecos or []:
        print(f"  Endereço: {e.logradouro}, {e.num} - {e.bairro} - "
              f"{e.cidade}/{e.estado} - CEP {e.cep}")


def _ler_novo_texto(msg, atual):
    """Enter mantém o valor atual; senão, só aceita letras e espaços."""
    while True:
        valor = input(f"{msg} [{atual}]: ").strip()
        if not valor:
            return atual
        if valor.replace(" ", "").isalpha():
            return valor
        print("Valor inválido! Digite apenas letras e espaços.")


def update_usuario():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nAtualizando um usuário no Cassandra")

    cpf = ler_cpf("CPF do usuário: ")
    consulta = sessao.prepare(
        "SELECT cpf, nome, sobrenome, email, senha, enderecos FROM usuario WHERE cpf = ?")
    atual = sessao.execute(consulta, (cpf,)).one()
    if atual is None:
        print("Usuário não encontrado no Cassandra.")
        return

    print("\nDados atuais:")
    _mostrar_usuario(atual)
    print("\nEnter mantém o valor atual. O CPF é a chave e não pode ser alterado.")

    nome = _ler_novo_texto("Nome", atual.nome)
    sobrenome = _ler_novo_texto("Sobrenome", atual.sobrenome)

    senha = input("Nova senha: ")
    senha = hashlib.sha256(senha.encode()).hexdigest() if senha else atual.senha

    while True:
        email = input(f"E-mail [{atual.email}]: ").strip().lower() or atual.email
        if email == atual.email or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            break
        print("E-mail inválido. Exemplo: paola.silva@teste.com")

    enderecos = atual.enderecos
    if ler_sim_nao("Substituir o(s) endereço(s) (S/N)? ") == "S":
        enderecos = _ler_enderecos_usuario()

    comando = sessao.prepare(
        "UPDATE usuario SET nome = ?, sobrenome = ?, email = ?, senha = ?, enderecos = ? "
        "WHERE cpf = ? IF EXISTS")
    resultado = sessao.execute(comando, (nome, sobrenome, email, senha, enderecos, cpf))
    if not resultado.was_applied:
        print("Usuário não encontrado. Nada foi gravado.")
        return
    print("\nUsuário atualizado no Cassandra:")
    _mostrar_usuario(sessao.execute(consulta, (cpf,)).one())


# ================== VENDEDOR ==================
def _ler_tipo_endereco(msg):
    while True:
        tipo = input(msg).strip().lower()
        if tipo in ("comercial", "entrega", "cobranca"):
            return tipo
        print("Tipo inválido. Digite comercial, entrega ou cobranca.")


#INSERT
def insert_vendedor():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nInserindo um novo vendedor no Cassandra")

    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ: ")
    consulta = sessao.prepare("SELECT cpf_cnpj FROM vendedor WHERE cpf_cnpj = ?")
    if sessao.execute(consulta, (cpf_cnpj,)).one():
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
        enderecos.append(EnderecoVendedor(
            tipo=_ler_tipo_endereco("Tipo (comercial/entrega/cobranca): "),
            logradouro=ler_logradouro("Logradouro: "),
            bairro=ler_texto("Bairro: "),
            cidade=ler_texto("Cidade: "),
            estado=ler_texto("Estado (sigla): "),
            cep=ler_cep("CEP: "),
        ))
        key = ler_sim_nao("Deseja cadastrar um novo endereço (S/N)? ")

    comando = sessao.prepare(
        "INSERT INTO vendedor (cpf_cnpj, nome_fantasia, razao_social, senha, telefone, "
        "email, enderecos) VALUES (?, ?, ?, ?, ?, ?, ?) IF NOT EXISTS")
    resultado = sessao.execute(
        comando, (cpf_cnpj, nome_fantasia, razao_social, senha, telefone, email, enderecos))
    if resultado.was_applied:
        print(f"Vendedor inserido no Cassandra (CPF/CNPJ {cpf_cnpj}).")
    else:
        print("Já existe vendedor com esse CPF/CNPJ. Nada foi gravado.")


# ================== PRODUTO ==================
def _normalizar(texto):
    """Para comparar textos ignorando maiúsculas, acentos e espaços sobrando."""
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    sem_acento = "".join(c for c in decomposto if not unicodedata.combining(c))
    return " ".join(sem_acento.split())


def _buscar_produtos(sessao, categoria, nome=""):
    """Produtos da categoria (e do nome, se informado), tolerando acentos e maiúsculas.

    1) lê só as chaves de partição (categorias existentes) e escolhe as equivalentes;
    2) consulta cada partição escolhida e compara o nome aqui no programa.
    """
    alvo_categoria, alvo_nome = _normalizar(categoria), _normalizar(nome)
    categorias = [linha.categoria for linha in
                  sessao.execute("SELECT DISTINCT categoria FROM produto_por_categoria")
                  if _normalizar(linha.categoria) == alvo_categoria]
    consulta = sessao.prepare("SELECT * FROM produto_por_categoria WHERE categoria = ?")
    return [p for c in categorias for p in sessao.execute(consulta, (c,))
            if not alvo_nome or _normalizar(p.nome) == alvo_nome]


def _ler_obrigatorio(msg):
    while True:
        valor = input(msg).strip()
        if valor:
            return valor
        print("Campo obrigatório.")


def _ler_estoque(msg):
    while True:
        valor = input(msg).strip()
        if valor.isdecimal() and int(valor) < 2**31:
            return int(valor)
        print("Estoque inválido! Digite um número inteiro maior ou igual a zero.")


def _ler_valor(msg):
    while True:
        try:
            valor = Decimal(input(msg).strip().replace(",", "."))
            if valor.is_finite() and valor >= 0:
                return valor
        except InvalidOperation:
            pass
        print("Valor inválido! Exemplo: 149,90")


def _resumo_vendedor(vend):
    """Copia para dentro do produto os dados do vendedor (endereço de entrega, se houver)."""
    envio = ""
    enderecos = vend.enderecos or []
    if enderecos:
        e = next((e for e in enderecos if e.tipo == "entrega"), enderecos[0])
        envio = f"{e.logradouro} - {e.cidade}"
    return VendedorResumo(vend.cpf_cnpj, vend.nome_fantasia, vend.telefone, vend.email, envio)


#INSERT
def insert_produto():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nInserindo um novo produto no Cassandra")

    # o vendedor é conferido antes, para não perder o que já foi digitado
    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ do Vendedor deste produto: ")
    consulta = sessao.prepare("SELECT * FROM vendedor WHERE cpf_cnpj = ?")
    vend = sessao.execute(consulta, (cpf_cnpj,)).one()
    if vend is None:
        print("Vendedor não encontrado no Cassandra. Produto não cadastrado.")
        return

    # categoria em minúsculas: é a chave de partição usada nas buscas
    categoria = ler_texto("Categoria: ").lower()
    nome = _ler_obrigatorio("Nome do Produto: ")
    for p in _buscar_produtos(sessao, categoria, nome):
        if p.vendedor and p.vendedor.cpf_cnpj == cpf_cnpj:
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

    comando = sessao.prepare(
        "INSERT INTO produto_por_categoria (categoria, nome, id, descricao, estoque, "
        "valor, fotos, vendedor) VALUES (?, ?, ?, ?, ?, ?, ?, ?)")
    produto_id = uuid.uuid4()
    sessao.execute(comando, (categoria, nome, produto_id, descricao, estoque, valor,
                             fotos, _resumo_vendedor(vend)))
    print(f"Produto inserido no Cassandra (id {produto_id}).")


#SEARCH
def search_produto():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nBuscando produtos no Cassandra")

    categoria = ler_texto("Categoria: ")
    nome = input("Nome do produto (Enter lista a categoria toda): ").strip()
    produtos = _buscar_produtos(sessao, categoria, nome)

    if not produtos:
        print("Nenhum produto encontrado.")
        return
    for p in produtos:
        print(f"\n{p.nome} | R$ {p.valor:.2f} | estoque: {p.estoque}")
        print(f"  Descrição: {p.descricao}")
        print(f"  Fotos: {', '.join(p.fotos or [])}")
        if p.vendedor:
            print(f"  Vendedor: {p.vendedor.nome_fantasia} (CPF/CNPJ {p.vendedor.cpf_cnpj})")
            print(f"  Envio: {p.vendedor.endereco_envio}")
    print(f"\n{len(produtos)} produto(s) na categoria '{categoria}'.")


# ================== COMPRA ==================
def _ler_indice(msg, total):
    while True:
        valor = input(msg).strip()
        if valor.isdecimal() and int(valor) < total:
            return int(valor)
        print("Número inválido.")


def _ler_quantidade(msg):
    while True:
        valor = input(msg).strip()
        if valor.isdecimal() and 0 < int(valor) < 2**31:
            return int(valor)
        print("Quantidade inválida! Digite um número inteiro maior que zero.")


def _escolher_endereco(enderecos):
    if len(enderecos) == 1:
        e = enderecos[0]
    else:
        print("Endereços cadastrados:")
        for i, e in enumerate(enderecos):
            print(i, "-", e.logradouro, ",", e.cidade)
        e = enderecos[_ler_indice("Escolha o número do endereço de entrega: ", len(enderecos))]
    return EnderecoUsuario(*(getattr(e, campo) for campo in EnderecoUsuario._fields))


#INSERT
def insert_compra():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nInserindo uma nova compra no Cassandra")

    cpf = ler_cpf("CPF do Usuário: ")
    consulta = sessao.prepare("SELECT enderecos FROM usuario WHERE cpf = ?")
    usuario = sessao.execute(consulta, (cpf,)).one()
    if usuario is None:
        print("Usuário não encontrado no Cassandra. Compra não cadastrada.")
        return
    if not usuario.enderecos:
        print("Usuário não possui endereço cadastrado. Compra não cadastrada.")
        return

    cpf_cnpj = ler_cpf_cnpj("CPF/CNPJ do Vendedor: ")
    consulta = sessao.prepare("SELECT cpf_cnpj FROM vendedor WHERE cpf_cnpj = ?")
    if sessao.execute(consulta, (cpf_cnpj,)).one() is None:
        print("Vendedor não encontrado no Cassandra. Compra não cadastrada.")
        return

    endereco = _escolher_endereco(usuario.enderecos)

    itens = []
    key = "S"
    while key != "N":
        categoria = ler_texto("Categoria do Produto: ")
        nome = _ler_obrigatorio("Nome do Produto: ")
        produto = next((p for p in _buscar_produtos(sessao, categoria, nome)
                        if p.vendedor and p.vendedor.cpf_cnpj == cpf_cnpj), None)
        if produto is None:
            print("Produto não encontrado para esse vendedor.")
        else:
            quantidade = _ler_quantidade("Quantidade: ")
            itens.append(ItemCompra(produto.id, produto.nome, quantidade, produto.valor))
        key = ler_sim_nao("Deseja adicionar outro produto (S/N)? ")

    if not itens:
        print("Nenhum produto adicionado. Compra não cadastrada.")
        return

    comando = sessao.prepare(
        "INSERT INTO compra_por_usuario (cpf_usuario, id, status, endereco_entrega, "
        "cpf_cnpj_vendedor, itens) VALUES (?, ?, ?, ?, ?, ?)")
    compra_id = uuid.uuid1()  # timeuuid: guarda o momento da compra
    sessao.execute(comando, (cpf, compra_id, True, endereco, cpf_cnpj, itens))
    total = sum(i.quantidade * i.preco_unitario for i in itens)
    print(f"Compra inserida no Cassandra (id {compra_id}). Total: R$ {total:.2f}")


def _data_da_compra(compra_id):
    """Extrai do timeuuid o momento da compra, no horário local."""
    # o uuid1 conta intervalos de 100 ns desde 15/10/1582
    segundos = (compra_id.time - 0x01B21DD213814000) / 1e7
    return datetime.fromtimestamp(segundos).strftime("%d/%m/%Y %H:%M:%S")


def _listar_compras(compras):
    for i, c in enumerate(compras):
        itens = ", ".join(f"{item.quantidade}x {item.nome}" for item in c.itens or [])
        total = sum(item.quantidade * item.preco_unitario for item in c.itens or [])
        print(f"  [{i}] {_data_da_compra(c.id)} | {itens} | R$ {total:.2f}")


#DELETE
def delete_compra():
    sessao = obter_sessao()
    if sessao is None:
        return
    print("\nApagando uma compra no Cassandra")

    cpf = ler_cpf("CPF do Usuário: ")
    consulta = sessao.prepare(
        "SELECT id, itens FROM compra_por_usuario WHERE cpf_usuario = ?")
    compras = list(sessao.execute(consulta, (cpf,)))
    if not compras:
        print("Nenhuma compra encontrada para esse CPF.")
        return

    print("Compras do usuário:")
    _listar_compras(compras)
    escolha = input("Número da compra a apagar (Enter cancela): ").strip()
    if not escolha:
        print("Operação cancelada.")
        return
    if not (escolha.isdecimal() and int(escolha) < len(compras)):
        print("Número inválido. Nada foi apagado.")
        return
    if ler_sim_nao("Confirma a exclusão (S/N)? ") != "S":
        print("Operação cancelada.")
        return

    comando = sessao.prepare(
        "DELETE FROM compra_por_usuario WHERE cpf_usuario = ? AND id = ? IF EXISTS")
    if not sessao.execute(comando, (cpf, compras[int(escolha)].id)).was_applied:
        print("A compra já não existia. Nada foi apagado.")
        return
    print("Compra apagada do Cassandra.")

    restantes = list(sessao.execute(consulta, (cpf,)))
    print(f"\nCompras restantes: {len(restantes)}")
    _listar_compras(restantes)


# ================== LISTAR ==================
# Leitura da tabela inteira: adequada só para o pequeno volume deste exercício.
# A senha não entra em nenhuma das consultas.
def listar_usuarios():
    sessao = obter_sessao()
    if sessao is None:
        return
    usuarios = sorted(
        sessao.execute("SELECT cpf, nome, sobrenome, email, enderecos FROM usuario"),
        key=lambda u: _normalizar(u.nome))
    for u in usuarios:
        print()
        _mostrar_usuario(u)
    print(f"\n{len(usuarios)} usuário(s) no Cassandra.")


def listar_vendedores():
    sessao = obter_sessao()
    if sessao is None:
        return
    vendedores = sorted(
        sessao.execute("SELECT cpf_cnpj, nome_fantasia, razao_social, telefone, email, "
                       "enderecos FROM vendedor"),
        key=lambda v: _normalizar(v.nome_fantasia))
    for v in vendedores:
        print(f"\n{v.nome_fantasia} ({v.razao_social}) | CPF/CNPJ: {v.cpf_cnpj}")
        print(f"  Telefone: {v.telefone} | E-mail: {v.email}")
        for e in v.enderecos or []:
            print(f"  Endereço {e.tipo}: {e.logradouro} - {e.bairro} - "
                  f"{e.cidade}/{e.estado} - CEP {e.cep}")
    print(f"\n{len(vendedores)} vendedor(es) no Cassandra.")


def listar_produtos():
    sessao = obter_sessao()
    if sessao is None:
        return
    produtos = sorted(
        sessao.execute("SELECT categoria, nome, valor, estoque FROM produto_por_categoria"),
        key=lambda p: (_normalizar(p.categoria), _normalizar(p.nome)))
    print()
    for p in produtos:
        print(f"{p.categoria} | {p.nome} | R$ {p.valor:.2f} | estoque: {p.estoque}")
    print(f"\n{len(produtos)} produto(s) no Cassandra.")


def listar_compras():
    sessao = obter_sessao()
    if sessao is None:
        return
    compras = list(sessao.execute("SELECT cpf_usuario, id, itens FROM compra_por_usuario"))
    por_usuario = {}
    for c in compras:
        por_usuario.setdefault(c.cpf_usuario, []).append(c)
    # o Cassandra não faz JOIN: os nomes vêm de outra consulta e são juntados aqui
    nomes = {u.cpf: f"{u.nome} {u.sobrenome}"
             for u in sessao.execute("SELECT cpf, nome, sobrenome FROM usuario")}
    for cpf, do_usuario in sorted(por_usuario.items()):
        print(f"\n{nomes.get(cpf, '(usuário não encontrado)')} | CPF {cpf}:")
        _listar_compras(do_usuario)
    print(f"\n{len(compras)} compra(s) no Cassandra.")