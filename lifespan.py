from contextlib import asynccontextmanager
from fastapi import FastAPI
from kafka import KafkaAdminClient
from kafka.admin import NewTopic
from kafka.errors import TopicAlreadyExistsError

from const import BOOTSTRAP_SERVERS, TICKETS_TOPIC, NUM_PARTITIONS, REPLICATION_FACTOR
from logger import Logger
from models import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    Logger().logger.info('Starting application')
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        kafka_client = KafkaAdminClient(bootstrap_servers=BOOTSTRAP_SERVERS)
        tickets_topic = NewTopic(name=TICKETS_TOPIC,
                                 num_partitions=NUM_PARTITIONS,
                                 replication_factor=REPLICATION_FACTOR,
                                 topic_configs={'retention.ms': 3_600_000})
        try:
            kafka_client.create_topics([tickets_topic])
        except TopicAlreadyExistsError:
            Logger().logger.error(f'Topic {TICKETS_TOPIC} already exists', exc_info=True)
    yield
    await engine.dispose()
    kafka_client.close()
    Logger().logger.info('Finishing application')
