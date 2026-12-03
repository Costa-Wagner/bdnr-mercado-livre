"""EX4: conexão com o Cassandra (Astra DB).

A conexão é tardia: importar este módulo não conecta. Ela só acontece na
primeira chamada de obter_sessao() e é reaproveitada nas seguintes.
"""
import atexit
import os

from dotenv import load_dotenv

load_dotenv()

_cluster = None
_sessao = None


def obter_sessao():
    """Devolve a sessão do Cassandra, ou None se não for possível conectar."""
    global _cluster, _sessao
    if _sessao is not None:
        return _sessao

    bundle = os.getenv("ASTRA_SCB_PATH")
    token = os.getenv("ASTRA_DB_TOKEN")
    keyspace = os.getenv("ASTRA_KEYSPACE", "mercadolivre")

    if not bundle or not token:
        print("Configure ASTRA_SCB_PATH e ASTRA_DB_TOKEN no arquivo .env.")
        return None
    if not os.path.isfile(bundle):
        print(f"Bundle do Astra não encontrado em: {bundle}")
        return None

    cluster = None
    try:
        # import aqui dentro: sem o driver, o resto do menu continua funcionando
        from cassandra.auth import PlainTextAuthProvider
        from cassandra.cluster import Cluster

        print("Conectando ao Cassandra...")
        cluster = Cluster(
            cloud={"secure_connect_bundle": bundle},
            auth_provider=PlainTextAuthProvider("token", token),
        )
        sessao = cluster.connect(keyspace)
    except Exception as erro:
        if cluster is not None:
            cluster.shutdown()
        print(f"Não foi possível conectar ao Cassandra ({type(erro).__name__}).")
        print("Verifique no painel do Astra se o banco está Active (e não Hibernated).")
        return None

    _cluster, _sessao = cluster, sessao
    return _sessao


def fechar_conexao():
    """Encerra a conexão, se houver uma aberta."""
    global _cluster, _sessao
    if _cluster is not None:
        _cluster.shutdown()
    _cluster = _sessao = None


atexit.register(fechar_conexao)
