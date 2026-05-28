import random
import time

from logger import log_error, log_info


def _short_text(value, limit=60):
    if value is None:
        return ""

    text = str(value).replace("\n", " ")
    if len(text) <= limit:
        return text
    return text[:limit - 3] + "..."


async def answer_message(message, text=None, **kwargs):
    """Send a VK answer with a unique random_id and timing logs."""
    kwargs.setdefault("random_id", random.randint(1, 2_147_483_647))

    started = time.monotonic()
    try:
        response = await message.answer(text, **kwargs)
    except Exception as exc:
        elapsed_ms = int((time.monotonic() - started) * 1000)
        log_error(
            "VK_SEND_ERROR",
            f"Failed to answer VK ID {message.from_id} after {elapsed_ms} ms",
            exc,
        )
        raise

    elapsed_ms = int((time.monotonic() - started) * 1000)
    log_info(
        f"Answer sent to VK ID {message.from_id} in {elapsed_ms} ms: "
        f"text={_short_text(text)!r}"
    )
    return response
