from urllib.parse import parse_qs

from linebot.v3.messaging import (
    FlexMessage,
    FlexContainer,
    TextMessage,
    QuickReply,
    QuickReplyItem,
    MessageAction,
)

from modules.location.google_places_service import (
    is_within_fuxing_bounds,
)
from modules.location.merchant_location_service import (
    find_nearby_merchants,
)
from modules.location.nearby_restaurant_flex import (
    create_nearby_restaurant_carousel,
)
from modules.location.category_menu import (
    create_category_quick_reply,
)


def handle_nearby_restaurants(data):
    """
    處理附近餐廳查詢（僅限桃園市復興區）。

    Postback 範例：
    nearby_restaurants&lat=24.81&lng=121.35
    """

    if not data.startswith("nearby_restaurants&"):
        return None

    try:
        query_string = data.split("&", 1)[1]
        params = parse_qs(query_string)

        latitude = float(params["lat"][0])
        longitude = float(params["lng"][0])

        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("coordinates out of range")

    except (KeyError, ValueError, IndexError):
        return TextMessage(
            text="位置資料有誤，請重新傳送目前位置。"
        )

    # Restrict nearby restaurant recommendations strictly to Fuxing District, Taoyuan City.
    if not is_within_fuxing_bounds(latitude, longitude):
        return TextMessage(
            text=(
                "📍 你目前的位置不在桃園市復興區範圍內。\n"
                "「附近餐廳」功能僅限推薦桃園市復興區內的餐廳，"
                "不會導向台北或其他縣市店家。\n\n"
                "👉 你可以直接點選下方「🍽️ 復興區餐廳」瀏覽收錄名單，"
                "或在傳送位置時將地標移至桃園市復興區再試一次！"
            ),
            quick_reply=QuickReply(
                items=[
                    QuickReplyItem(
                        action=MessageAction(
                            label="🍽️ 復興區餐廳",
                            text="餐廳",
                        )
                    ),
                    QuickReplyItem(
                        action=MessageAction(
                            label="📍 景點導覽",
                            text="景點導覽",
                        )
                    ),
                ]
            ),
        )

    restaurants = find_nearby_merchants(
        latitude,
        longitude,
        limit=5,
        category="餐廳",
    )

    if not restaurants:
        return TextMessage(
            text=(
                "目前尚未取得餐廳定位資料，"
                "附近餐廳功能正在建置中。"
            )
        )

    carousel = create_nearby_restaurant_carousel(
        restaurants
    )

    if carousel is None:
        return TextMessage(
            text="目前找不到附近餐廳，請稍後再試一次。"
        )

    return FlexMessage(
        alt_text="附近餐廳推薦",
        contents=FlexContainer.from_dict(carousel),
        quick_reply=create_category_quick_reply(
            latitude,
            longitude,
        ),
    )