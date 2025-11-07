import asyncio
from aiohttp import ClientSession, ClientTimeout
from typing import Optional

_AREAS_URL = "https://api.hh.ru/areas"
_USER_AGENT = "HHVacancyBot/1.0 (+aiogram; contact: bot@example.com)"

class AreasCache:
    def __init__(self):
        self._areas = None
        self._lock = asyncio.Lock()

    async def _download(self) -> list[dict]:
        timeout = ClientTimeout(total=10)
        async with ClientSession(timeout=timeout, headers={"User-Agent": _USER_AGENT}) as s:
            async with s.get(_AREAS_URL) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def get(self) -> list[dict]:
        async with self._lock:
            if self._areas is None:
                self._areas = await self._download()
            return self._areas

    async def find_city_id(self, city_name: str) -> Optional[str]:
        areas = await self.get()
        target = city_name.casefold()

        def dfs(nodes):
            for n in nodes:
                name = (n.get("name") or "").casefold()
                if name == target:
                    return n.get("id")
                sub = n.get("areas") or []
                found = dfs(sub)
                if found:
                    return found
            return None

        return dfs(areas)

areas_cache = AreasCache()
