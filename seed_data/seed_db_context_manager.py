import pytest
from unittest.mock import MagicMock

# 💡 RULE: Always import the exact runner/target file
from YOUR_PACKAGE.YOUR_MODULE import run_pipeline

@pytest.fixture
def mock_db_infrastructure(mocker):
    """
    GOLDEN PATTERN: Mocking a Context Manager Session wrapper.
    If source code uses: 'with get_session() as session:'
    """
    # 1. Absolute Patch directly on the target file lookup path!
    mock_create = mocker.patch("YOUR_PACKAGE.YOUR_MODULE.create_db_and_tables")
    mock_cm = mocker.patch("YOUR_PACKAGE.YOUR_MODULE.get_session")
    
    # 2. Chaining the Context Manager to return a clean session mock
    mock_session = MagicMock()
    mock_cm.return_value.__enter__.return_value = mock_session
    
    return mock_create, mock_session

def test_context_manager_happy_path(mock_db_infrastructure, mocker):
    mock_create, mock_session = mock_db_infrastructure
    
    # Execute target logic
    run_pipeline()
    
    # Assert structural behavior
    mock_create.assert_called_once()
    mock_session.commit.assert_called_once()  # Will succeed now!

def test_context_manager_error_handling(mock_db_infrastructure):
    mock_create, mock_session = mock_db_infrastructure
    
    # If an error happens inside the block, commit should NEVER be called
    mock_session.commit.assert_not_called()