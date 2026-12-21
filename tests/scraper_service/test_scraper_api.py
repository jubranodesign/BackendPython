import logging
import pytest
from unittest.mock import MagicMock
from requests.exceptions import HTTPError, Timeout, RequestException

from scraper_service.scraper_api import fetch_studies, API_URL


def test_fetch_studies_success(mocker):
    mock_response = MagicMock()
    mock_response.json.return_value = {"studies": [{"id": 1, "title": "Study 1"}]}
    mock_response.raise_for_status.return_value = None

    mock_get = mocker.patch("requests.get", return_value=mock_response)

    result = fetch_studies(page_size=3)

    assert result == [{"id": 1, "title": "Study 1"}]
    mock_get.assert_called_once_with(API_URL, params={"pageSize": 3, "format": "json"}, timeout=10)


@pytest.mark.parametrize("invalid_size", [0, -5, "invalid", None])
def test_fetch_studies_invalid_page_size(invalid_size):
    with pytest.raises(ValueError, match="page_size must be a positive integer greater than 0."):
        fetch_studies(page_size=invalid_size)


def test_fetch_studies_timeout(mocker, caplog):
    mocker.patch("requests.get", side_effect=Timeout("Connection timed out"))

    with caplog.at_level(logging.ERROR):
        result = fetch_studies(page_size=5)

    assert result == []
    assert "Timeout exceeded while fetching studies from API (timeout=10s)." in caplog.text


def test_fetch_studies_http_error(mocker, caplog):
    mock_response = MagicMock()
    mock_response.status_code = 500

    http_err = HTTPError("500 Server Error")
    http_err.response = mock_response

    mocker.patch("requests.get", side_effect=http_err)

    with caplog.at_level(logging.ERROR):
        result = fetch_studies(page_size=5)

    assert result == []
    assert "HTTP error occurred: 500 Server Error - Status: 500" in caplog.text


def test_fetch_studies_general_request_exception(mocker, caplog):
    mocker.patch("requests.get", side_effect=RequestException("DNS lookup failed"))

    with caplog.at_level(logging.ERROR):
        result = fetch_studies(page_size=5)

    assert result == []
    assert "Network error occurred while contacting API: DNS lookup failed" in caplog.text
