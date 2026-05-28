from math import ceil

from vkbottle import Keyboard, KeyboardButtonColor, Text


INLINE_ITEMS_PER_PAGE = 4


def get_paginated_inline_keyboard(items, page, item_payload_factory, page_payload_factory):
    """Build an inline keyboard with one long item per row and page navigation."""
    total_pages = max(1, ceil(len(items) / INLINE_ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))

    start = page * INLINE_ITEMS_PER_PAGE
    page_items = items[start:start + INLINE_ITEMS_PER_PAGE]

    kb = Keyboard(inline=True)

    for index, item in enumerate(page_items):
        kb.add(Text(item["name"], payload=item_payload_factory(item)))
        if index < len(page_items) - 1 or total_pages > 1:
            kb.row()

    if total_pages > 1:
        if page > 0:
            kb.add(
                Text("Назад", payload=page_payload_factory(page - 1)),
                color=KeyboardButtonColor.SECONDARY,
            )
        if page < total_pages - 1:
            kb.add(
                Text("Далее", payload=page_payload_factory(page + 1)),
                color=KeyboardButtonColor.PRIMARY,
            )

    return kb.get_json(), page + 1, total_pages
