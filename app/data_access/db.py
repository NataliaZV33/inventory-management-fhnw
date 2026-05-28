from sqlmodel import SQLModel, Session, create_engine

DATABASE_URL = "sqlite:///inventory.db"

engine = create_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"check_same_thread": False},
)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    return Session(engine)