import aiohttp
import asyncio
import logging
from typing import Any, Dict

# 1. Настраиваем логгер вместо print
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExternalServiceError(Exception):
    """Исключение для ошибок при работе с внешним API."""
    def __init__(self, message: str, status_code: int = 503):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

async def fetch_data(session: aiohttp.ClientSession, url: str) -> Dict[str, Any]:
  
    try:
        async with session.get(url) as response:
            # 4. Проверяем HTTP-статус
            response.raise_for_status()
            return await response.json()
    except aiohttp.ClientResponseError as e:
        # Ошибка HTTP (4xx, 5xx)
        logger.error(f"HTTP error from {url}: {e.status} - {e.message}")
        raise ExternalServiceError(f"Внешний сервис вернул ошибку: {e.status}", status_code=e.status)
    except aiohttp.ClientError as e:
        # Ошибка сети/подключения
        logger.error(f"Network error while connecting to {url}: {e}")
        raise ExternalServiceError(f"Ошибка подключения к внешнему сервису: {e}")
    except asyncio.TimeoutError:
        # Специфичная обработка таймаута, если нужно
        logger.error(f"Timeout error while connecting to {url}")
        raise ExternalServiceError("Внешний сервис не ответил вовремя")
    except Exception as e:
        # Непредвиденная ошибка
        logger.exception(f"Unexpected error while fetching {url}: {e}")
        raise ExternalServiceError(f"Внутренняя ошибка при запросе к внешнему сервису")


async def main():
    # 5. Сессия создается один раз на всю работу main
    async with aiohttp.ClientSession() as session:
        url = "https://api.scolibri.ru/data"
        try:
            # 6. Таймаут применяется ко всему вызову fetch_data
            result = await asyncio.wait_for(fetch_data(session, url), timeout=3.0)
            logger.info(f"Получен результат: {result}")
        except asyncio.TimeoutError:
            logger.error("Внешний сервис слишком медленный! (Таймаут 3 сек)")
        except ExternalServiceError as e:
            logger.error(f"Ошибка внешнего сервиса (код {e.status_code}): {e.message}")
        except Exception as e:
            logger.exception(f"Необработанная ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())
    












		