"""EX5: conexão com o Neo4j (AuraDB).

O usuário (NEO4J_USER) deve ser copiado do arquivo de credenciais da Aura: nas
instâncias novas ele pode não ser "neo4j".

A conexão é tardia: importar este módulo não conecta. Ela só acontece na
primeira chamada de obter_driver() e é reaproveitada nas seguintes.
"""
import atexit
import os

from dotenv import load_dotenv

load_dotenv()

_driver = None


def obter_driver():
    """Devolve o driver do Neo4j já testado, ou None se não for possível conectar."""
    global _driver
    if _driver is not None:
        return _driver

    uri = os.getenv("NEO4J_URI")
    usuario = os.getenv("NEO4J_USER")
    senha = os.getenv("NEO4J_PASSWORD")
    if not uri or not usuario or not senha:
        print("Configure NEO4J_URI, NEO4J_USER e NEO4J_PASSWORD no arquivo .env.")
        return None

    driver = None
    try:
        # import aqui dentro: sem o driver, o resto do menu continua funcionando
        import certifi
        from neo4j import GraphDatabase, TrustCustomCAs

        # O Python de alguns Windows não reconhece a autoridade que assina o certificado
        # da Aura (SSL.com). Por isso usamos a lista de certificados do certifi.
        # Com trusted_certificates o esquema não leva "+s": a criptografia é ligada abaixo.
        if "://" in uri:
            uri = "neo4j://" + uri.split("://", 1)[1]

        print("Conectando ao Neo4j...")
        driver = GraphDatabase.driver(
            uri, auth=(usuario, senha), encrypted=True,
            trusted_certificates=TrustCustomCAs(certifi.where()),
            # sem avisos do servidor: ele reclama de tipos de relação que ainda não existem
            # na primeira vez em que consultamos um tipo (comportamento normal do Neo4j)
            notifications_min_severity="OFF")
        driver.verify_connectivity()
    except Exception as erro:
        if driver is not None:
            driver.close()
        # só o tipo do erro: a mensagem pode trazer o endereço da instância
        print(f"Não foi possível conectar ao Neo4j ({type(erro).__name__}).")
        print("Verifique no console da Aura se a instância está Running (e não pausada) "
              "e confira o .env.")
        return None

    _driver = driver
    return _driver


def fechar_conexao():
    """Encerra a conexão, se houver uma aberta."""
    global _driver
    if _driver is not None:
        _driver.close()
    _driver = None


atexit.register(fechar_conexao)
