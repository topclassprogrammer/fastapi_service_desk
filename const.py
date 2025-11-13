import os
from enum import Enum, auto

from dotenv import load_dotenv


load_dotenv()

POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")

BOOTSTRAP_SERVERS = os.getenv('BOOTSTRAP_SERVERS')
TICKET_CONSUMER_GROUP = os.getenv('TICKET_CONSUMER_GROUP')
TICKETS_TOPIC = os.getenv('TICKETS_TOPIC')
NUM_PARTITIONS = int(os.getenv('NUM_PARTITIONS'))
REPLICATION_FACTOR = int(os.getenv('REPLICATION_FACTOR'))

class StatusChoices(Enum):
    new = auto()
    in_progress = auto()
    done = auto()
