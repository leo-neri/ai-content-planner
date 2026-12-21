# services/image_service/managers/image_manager.py

import asyncio
import os
from dotenv import load_dotenv
import aiohttp

from content.utils.dtos import ImageDto

load_dotenv()

class ImageSource:
    async def get_images(self, query, session: aiohttp.ClientSession):
        pass

class PexelsImageSource(ImageSource):
    async def get_images(self, query, session: aiohttp.ClientSession):
        api_key = os.getenv('PEXELS_API_KEY')
        api_url = f"https://api.pexels.com/v1/search?query={query.replace(' ', '%20')}"
        headers = {"Authorization": api_key}

        async with session.get(api_url, headers=headers) as response:
            if response.status == 200:
                data = await response.json()
                source_photos = data["photos"]
                images = [ImageDto(photo["src"]["large"], photo["src"]["tiny"]) for photo in source_photos]
                return images
            else:
                return []

class UnsplashImageSource(ImageSource):
    async def get_images(self, query, session: aiohttp.ClientSession):
        return []

class ImageManager:
    def __init__(self, source: ImageSource = None):
        self.images = []
        if source is None:
            self.sources = [PexelsImageSource(), UnsplashImageSource()]
        else:
            self.sources = [source]

    async def get_images(self, query, session: aiohttp.ClientSession, keywords=None):
        # Se keywords não for fornecido, usa apenas a query
        if not keywords:
            tasks = [source.get_images(query, session) for source in self.sources]
            results = await asyncio.gather(*tasks)
            for images in results:
                self.images.extend(images)
            return self.images[:14]
        
        # Se keywords for fornecido, faz buscas combinadas e individuais
        all_images = []
        
        # Busca com todas as keywords combinadas (6 imagens)
        combined_query = f"{query} {' '.join(keywords)}"
        tasks = [source.get_images(combined_query, session) for source in self.sources]
        results = await asyncio.gather(*tasks)
        for images in results:
            all_images.extend(images[:6])  # Pega até 6 imagens da busca combinada
        
        # Busca individual por keyword (1 imagem por keyword)
        for keyword in keywords:
            keyword_query = f"{query} {keyword}"
            tasks = [source.get_images(keyword_query, session) for source in self.sources]
            results = await asyncio.gather(*tasks)
            for images in results:
                if images:  # Se encontrou alguma imagem
                    all_images.append(images[0])  # Pega apenas a primeira imagem
        
        return all_images

