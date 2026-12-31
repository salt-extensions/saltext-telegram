"""
:codeauthor: :email:`Roald Nefs (info@roaldnefs.com)`

Test cases for salt.modules.telegram.
"""

from unittest.mock import MagicMock
from unittest.mock import Mock

import pytest

from saltext.telegram.modules import telegram


class RequestMock(Mock):
    """
    Request Mock
    """

    def get(self, *args, **kwargs):
        return RequestResponseMock()

    def put(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        return RequestPutResponseMock()

    def delete(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        return RequestResponseMock()


class RequestResponseMock(Mock):
    """
    Request Response Mock
    """

    def json(self):
        return [
            {"url": "http://example.org", "_id": 1234},
        ]


class RequestPutResponseMock(Mock):
    """
    Request Put Response Mock
    """

    ok = True

    def json(self):
        return {"_id": 4321}


@pytest.fixture
def configure_loader_modules():
    module_globals = {
        "__salt__": {
            "config.get": MagicMock(
                return_value={
                    "telegram": {
                        "chat_id": "123456789",
                        "token": "000000000:xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
                    }
                }
            ),
            "requests.put": Mock(),
        },
        "requests": RequestMock(),
    }
    return {telegram: module_globals}


@pytest.mark.parametrize(
    "config, kwargs, expected",
    [
        ({}, {}, None),
        ({"telegram:thread_id": 42}, {}, 42),
        ({"telegram.thread_id": "42"}, {}, "42"),
        ({"telegram:thread_id": 42}, {"thread_id": 7}, 7),
        ({"telegram:thread_id": 42}, {"chat_id": "other"}, None),
        ({}, {"chat_id": "other", "thread_id": 7}, 7),
    ],
)
def test_post_message_topic(config, kwargs, expected):
    """Only send the selected chat's topic to the Telegram Bot API."""
    settings = {"telegram:chat_id": "default", "telegram:token": "test-token", **config}
    telegram.__salt__["config.get"].side_effect = settings.get
    telegram.requests.post.return_value.json.return_value = {"ok": True}

    assert telegram.post_message("Hello", **kwargs) is True
    payload = {"chat_id": kwargs.get("chat_id", "default"), "text": "Hello"}
    if expected is not None:
        payload["message_thread_id"] = expected
    telegram.requests.post.assert_called_once_with(
        "https://api.telegram.org/bottest-token/sendMessage", data=payload, timeout=120
    )


def test_post_message():
    """
    Test the post_message function.
    """
    message = "Hello World!"
    assert telegram.post_message(message)
