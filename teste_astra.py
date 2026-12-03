import os
from dotenv import load_dotenv
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider

load_dotenv()

cloud = {"secure_connect_bundle": os.environ["ASTRA_SCB_PATH"]}
auth = PlainTextAuthProvider("token", os.environ["ASTRA_DB_TOKEN"])
cluster = Cluster(cloud=cloud, auth_provider=auth)
session = cluster.connect(os.getenv("ASTRA_KEYSPACE", "mercadolivre"))

print("Conectado ao keyspace:", session.keyspace)

# Teste de permissão: cria e apaga uma tabela temporária
session.execute("CREATE TABLE IF NOT EXISTS teste_permissao (id int PRIMARY KEY)")
session.execute("DROP TABLE teste_permissao")
print("Permissão para criar tabelas: OK")

cluster.shutdown()