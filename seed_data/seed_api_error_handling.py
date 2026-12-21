import pytest
from requests.exceptions import HTTPError, Timeout
from YOUR_PACKAGE.YOUR_MODULE import run_pipeline

@pytest.fixture
def mock_api_client(mocker):
    """
    GOLDEN PATTERN: Patching third-party internal functions
    and setting up side_effects for infrastructure testing.
    """
    return mocker.patch("YOUR_PACKAGE.YOUR_MODULE.fetch_from_api")

def test_api_network_timeout(mock_api_client, caplog):
    # 1. Simulate infrastructure crash natively via side_effect
    mock_api_client.side_effect = Timeout("Gateway Timeout")
    
    run_pipeline()
    
    # 2. Validate behavior through native caplog fixture (Do NOT mock loggers!)
    assert "An error occurred during operation" in caplog.text
    assert "Gateway Timeout" in caplog.text

def test_api_http_error(mock_api_client, caplog):
    mock_api_client.side_effect = HTTPError("404 Not Found")
    
    run_pipeline()
    
    assert "404 Not Found" in caplog.text