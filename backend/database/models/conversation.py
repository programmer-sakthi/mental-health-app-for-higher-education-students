from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy import ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import TIMESTAMP

from database.database import Base


class Conversation(Base):

    __tablename__ = "conversations"

    id = Column(String, primary_key=True)

    user_id = Column(Integer)

    created_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )
