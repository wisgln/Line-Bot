
import pytest
from unittest.mock import patch, MagicMock
from types import SimpleNamespace

from handlers.postback_handler import handle_postback_event
from linebot.v3.messaging import TextMessage, FlexMessage


@pytest.mark.parametrize("data, expected_type", [
    ("menu_culture", FlexMessage),
    ("culture_view:culture007", FlexMessage),
    ("culture_view:culture008", FlexMessage),
    ("culture_quiz:quiz001:B", FlexMessage),
    ("culture_quiz_next:quiz002", FlexMessage),
    ("menu_nearby", TextMessage),
    ("menu_attraction", FlexMessage),
    ("menu_ai", TextMessage),
])
def test_postback(data, expected_type):
    event = SimpleNamespace(
        postback=SimpleNamespace(data=data),
        reply_token="test_token"
    )

    with patch("handlers.postback_handler.ApiClient"), \
         patch("handlers.postback_handler.MessagingApi") as mock_api:

        handle_postback_event(event, MagicMock())

        calls = mock_api.return_value.reply_message.call_args_list

        assert len(calls) == 1, (
            f"{data}: 回覆次數錯誤，實際為 {len(calls)} 次"
        )

        message = calls[0].args[0].messages[0]

        assert isinstance(message, expected_type), (
            f"{data}: 預期 {expected_type.__name__}，"
            f"實際為 {type(message).__name__}"
        )
