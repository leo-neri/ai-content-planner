# services/intelligence_service/generation_service/intelligence_source.py
from abc import ABC, abstractmethod

import aiohttp


class IntelligenceSource(ABC):
    @abstractmethod
    async def get_post_description(self, prompt: str, session: aiohttp.ClientSession) -> str:
        pass
