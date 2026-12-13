from unittest.mock import patch

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize(
    ("operation", "args", "kwargs"),
    [
        ("withdraw", (4.5,), {}),
        ("deposit", (4.5,), {}),
        ("deposit", (), {"amount": 4.5}),
    ],
)
def test_account_post_has_timeout_and_keeps_default_certificate_validation(
    operation, args, kwargs
):
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"
        response = getattr(client, operation)("customer", 12, *args, **kwargs)

    post.assert_called_once_with(
        f"https://example.test/account/{operation}",
        json={"login": "customer", "session": 12, "amount": 4.5},
        timeout=(3, 10),
    )
    assert response.code == OperationResponse.SUCCEED


def test_transport_timeout_returns_connection_error():
    client = ApiClient("https://example.test")
    with patch("ru.hse.client.ApiClient.requests.post", side_effect=requests.Timeout):
        response = client.get_balance("customer", 12)

    assert response.code == OperationResponse.CONNECTION_ERROR


def test_nested_response_preserves_text_with_delimiters():
    response = OperationResponse.from_string("4|3|5|1|detail|message")

    assert response.code == OperationResponse.INCORRECT_RESPONSE
    assert response.body.code == OperationResponse.UNDEFINED_ERROR
    assert response.body.body == "detail|message"
    assert str(response) == "INCORRECT RESPONCE[UNDEFINED ERROR[detail|message]]"
