from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from config.settings import settings


def build_database_url() -> str:
    db_type = settings.db_type.lower()

    if db_type == "sqlite":
        return f"sqlite:///{settings.sqlite_path}"

    if db_type == "postgres":
        return (
            f"postgresql+psycopg2://"
            f"{settings.postgres_user}:{settings.postgres_password}"
            f"@{settings.postgres_host}:{settings.postgres_port}"
            f"/{settings.postgres_db}"
        )

    if db_type == "mysql":
        return (
            f"mysql+pymysql://"
            f"{settings.mysql_user}:{settings.mysql_password}"
            f"@{settings.mysql_host}:{settings.mysql_port}"
            f"/{settings.mysql_db}"
        )

    raise ValueError(
        f"DB_TYPE no soportado: {settings.db_type}. "
        "Usa: sqlite, postgres o mysql."
    )


def get_engine() -> Engine:
    database_url = build_database_url()

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        echo=False,
    )

    return engine


def test_connection() -> bool:
    engine = get_engine()

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return True