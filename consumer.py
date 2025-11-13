from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable

from const import TICKETS_TOPIC, BOOTSTRAP_SERVERS, TICKET_CONSUMER_GROUP

from logger import Logger

while True:
    try:
        consumer = KafkaConsumer(bootstrap_servers=BOOTSTRAP_SERVERS,
                                 group_id=TICKET_CONSUMER_GROUP)
    except NoBrokersAvailable as e:
        Logger().logger.error("Brokers unavailable. Retrying.")
    else:
        Logger().logger.info("Successfully connected to Kafka brokers")
        consumer.subscribe([TICKETS_TOPIC])
        break
for record in consumer:
    Logger().logger.info(f"""
        Consumed value {record.value.decode()}
        with key {record.key.decode()}
        from partition {record.partition}
        at offset {record.offset} 
        """)
