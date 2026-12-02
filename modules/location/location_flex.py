from modules.location.opening_status import get_opening_status
from modules.attraction.flex_message import create_attraction_bubble


def create_nearby_carousel(attractions):
    """
    將附近景點製作成 LINE Flex Carousel。
    使用 2 號既有的景點卡片，再加入距離與營業狀態。
    """

    if not attractions:
        return None

    bubbles = []

    for attraction in attractions[:5]:
        # 使用 2 號既有的單一景點卡片
        bubble = create_attraction_bubble(attraction)

        distance = attraction.get("distance")
        opening_hours = attraction.get("opening_hours", "")
        status = get_opening_status(opening_hours)

        body_contents = bubble["body"]["contents"]
        insert_index = min(2, len(body_contents))

        # 加入 LBS 距離資訊
        if distance is not None:
            body_contents.insert(
                insert_index,
                {
                    "type": "text",
                    "text": f"📍 距離：約 {distance:.2f} km",
                    "size": "sm",
                    "color": "#555555",
                    "weight": "bold",
                    "wrap": True,
                    "margin": "md"
                }
            )
            insert_index += 1

        # 加入目前營業狀態
        body_contents.insert(
            insert_index,
            {
                "type": "text",
                "text": status,
                "size": "sm",
                "color": "#555555",
                "weight": "bold",
                "wrap": True,
                "margin": "sm"
            }
        )

        bubbles.append(bubble)

    return {
        "type": "carousel",
        "contents": bubbles
    }