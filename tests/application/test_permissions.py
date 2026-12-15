import pytest

from app.modules.auth.application.services import has_role
from app.modules.users.domain.entities import Role, User


@pytest.mark.parametrize("required", list(Role))
@pytest.mark.parametrize("actual", list(Role))
def test_role_permissions(required, actual):
    actor = User("actor@example.com", "", actual)
    assert has_role(actor, required) == (actual == required)
