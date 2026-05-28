import atexit
import fcntl
import os
import sys

from vkbottle.bot import Bot
from config import TOKEN
from handlers import register_handlers


LOCK_PATH = "logs/bot.lock"
_lock_file = None


def acquire_single_instance_lock():
    global _lock_file

    os.makedirs(os.path.dirname(LOCK_PATH), exist_ok=True)
    _lock_file = open(LOCK_PATH, "w")

    try:
        fcntl.flock(_lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(
            "Bot is already running or suspended. "
            "Stop the old bot process before starting a new one."
        )
        sys.exit(1)

    _lock_file.seek(0)
    _lock_file.truncate()
    _lock_file.write(str(os.getpid()))
    _lock_file.flush()


def release_single_instance_lock():
    if _lock_file:
        _lock_file.close()


def main():
    acquire_single_instance_lock()
    atexit.register(release_single_instance_lock)

    bot = Bot(token=TOKEN)
    register_handlers(bot)
    bot.run_forever()


if __name__ == "__main__":
    main()



