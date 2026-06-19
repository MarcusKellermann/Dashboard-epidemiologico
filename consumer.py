import redis
import json
import psycopg2
import pandas as pd

# =====================================
# REDIS
# =====================================

r = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

pubsub = r.pubsub()
pubsub.subscribe("covid_data")

print("Conectado ao Redis")

# =====================================
# POSTGRESQL
# =====================================

conn = psycopg2.connect(
    host="localhost",
    database="covid_db",
    user="postgres",
    password="marvin412"  # troque pela senha real
)

cursor = conn.cursor()

print("Conectado ao PostgreSQL")
print("Consumidor iniciado e aguardando eventos...")

# =====================================
# CONSUMIDOR
# =====================================

for message in pubsub.listen():

    try:

        print("Recebeu:", message)

        # ignora mensagens de subscribe
        if message["type"] != "message":
            continue

        payload = json.loads(message["data"])

        print("Evento recebido")

        df = pd.DataFrame(payload)

        for _, row in df.iterrows():

            cursor.execute(
                """
                INSERT INTO covid (
                    data,
                    estado,
                    casosacumulado,
                    casosnovos,
                    obitosacumulado,
                    obitosnovos
                )
                VALUES (%s,%s,%s,%s,%s,%s)
                """,
                (
                    row["data"],
                    row["estado"],
                    row["casosAcumulado"],
                    row["casosNovos"],
                    row["obitosAcumulado"],
                    row["obitosNovos"]
                )
            )

        conn.commit()

        print(f"{len(df)} registros inseridos com sucesso")

    except Exception as e:

        print("ERRO:", e)