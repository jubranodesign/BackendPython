import os
import sys
import pytest

# ==============================================================================
# GOLDEN PATTERN: RESOLVING MODULE NOT FOUND ERRORS WITHOUT SYS.MODULES MOCKING
# Injecting absolute and relative workspace paths to help python lookup engine.
# ==============================================================================
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../../YOUR_SERVICE_DIR"))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/../.."))

# Now internal package imports like 'from scraper_api import x' will pass smoothly
from YOUR_PACKAGE.YOUR_MODULE import run_pipeline

def test_isolated_workspace_execution(mocker):
    """
    Demonstrates that the test suite runs smoothly without polluting 
    sys.modules with artificial MagicMocks.
    """
    mock_func = mocker.patch("YOUR_PACKAGE.YOUR_MODULE.some_internal_call")
    run_pipeline()
    mock_func.assert_called_once()