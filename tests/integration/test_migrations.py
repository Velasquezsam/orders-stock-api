from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory

from app.core.database import engine


def test_upgrade_to_head_is_repeatable():
    assert engine.url.host == "db-test"
    assert engine.url.database == "orders_stock_test"
    config = Config("alembic.ini")
    head = ScriptDirectory.from_config(config).get_current_head()
    assert head is not None

    for _ in range(2):
        command.upgrade(config, "head")
        with engine.connect() as connection:
            context = MigrationContext.configure(connection)
            assert context.get_current_revision() == head
