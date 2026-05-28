import pytest
from unittest.mock import AsyncMock


@pytest.fixture
def mock_session(mocker):
    """Сессия mock для тестов"""
    
    session = AsyncMock()
    session.__aenter__.return_value = session
    session.add = mocker.MagicMock()
    
    return session
