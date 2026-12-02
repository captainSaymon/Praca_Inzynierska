import asyncio
import httpx


# Wysłanie zapytania z kluczem API async
async def send_async_request(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore, params: dict, max_retries: int = 3):
    async with semaphore:
        for attempt in range(max_retries):
            try:
                if params:
                    response = await client.get(url, params=params)
                else:
                    response = await client.get(url)

                if response.status_code == 200:
                    response.encoding = "utf-8"
                    return response

                if response.status_code == 429:
                    retry_after = float(response.headers.get("Retry-After", 1.5))
                    await asyncio.sleep(retry_after)
                    continue

                if response.status_code in (500, 502, 503, 504):
                    await asyncio.sleep(0.5 * (attempt + 1))
                    continue

                print(f"[HTTP {response.status_code}] dla {url}")
                return None

            except httpx.RequestError as e:
                print(f"[WEB ERROR] próba {attempt + 1}/{max_retries} dla {url}: {e}")
                await asyncio.sleep(0.5 * (attempt + 1))

            except Exception as e:
                print(f"[ERROR] dla {url}: {e}")
                return None

        print(f"[LIMIT] Brak poprawnej odpowiedzi dla {url}")
        return None