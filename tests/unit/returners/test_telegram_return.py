"""
Test Telegram Returner

:codeauthor: :email:`Roald Nefs (info@roaldnefs.com)`
"""

from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

import saltext.telegram.returners.telegram_return as telegram


@pytest.fixture
def configure_loader_modules():
    return {telegram: {}}


@pytest.mark.parametrize("thread_id", [None, 42])
def test_returner_topic(thread_id):
    """Request the topic option and pass it through when configured."""
    options = {"chat_id": "chat", "token": "test-token"}
    if thread_id is not None:
        options["thread_id"] = thread_id
    send = MagicMock(return_value=True)
    with (
        patch("salt.returners.get_returner_options", return_value=options) as get_options,
        patch.dict(telegram.__salt__, {"telegram.post_message": send}),
    ):
        assert telegram.returner({"return": True}) is True

    assert get_options.call_args.args[2]["thread_id"] == "thread_id"
    send.assert_called_once()
    assert send.call_args.kwargs == options


def test_returner():
    """
    Test to see if the Telegram returner sends a message
    """
    ret = {
        "id": "12345",
        "fun": "mytest.func",
        "fun_args": "myfunc args",
        "jid": "54321",
        "return": "The room is on fire as shes fixing her hair",
    }
    options = {"chat_id": "", "token": ""}

    with (
        patch(
            "saltext.telegram.returners.telegram_return._get_options",
            MagicMock(return_value=options),
        ),
        patch.dict(
            "saltext.telegram.returners.telegram_return.__salt__",
            {"telegram.post_message": MagicMock(return_value=True)},
        ),
    ):
        assert telegram.returner(ret) is True
