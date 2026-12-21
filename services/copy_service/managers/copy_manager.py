# services/copy_service/managers/copy_manager.py

import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

class CopySource:
    async def get_copy(self, query: str, social_media: str, session: aiohttp.ClientSession) -> str:
        raise NotImplementedError("Subclasses devem implementar este método.")

class ChatGPT4CopySource(CopySource):
    async def get_copy(self, query: str, social_media: str, session: aiohttp.ClientSession) -> str:
        api_key = os.getenv('OPENAI_API_KEY')
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }
        data = {
            'model': 'gpt-4',
            'messages': [
                {
                    "role": "system",
                    "content": "Você é um assistente virtual que escreve copys de posts de mídias sociais em português."
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            'temperature': 1,
            'max_tokens': 2048,
            'top_p': 1,
            'frequency_penalty': 0,
            'presence_penalty': 0,
        }

        try:
            async with session.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data) as resp:
                if resp.status == 200:
                    response = await resp.json()
                    return response['choices'][0]['message']['content'].strip()
                else:
                    error_message = await resp.text()
                    print(f"Erro na API do OpenAI (GPT-4): {resp.status} - {error_message}")
                    return ''
        except Exception as e:
            print(f"Exceção ao chamar a API do OpenAI (GPT-4): {e}")
            return ''

class ChatGPT35CopySource(CopySource):
    async def get_copy(self, query: str, social_media: str, session: aiohttp.ClientSession) -> str:
        api_key = os.getenv('OPENAI_API_KEY')
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }
        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    "role": "system",
                    "content": "Você é um assistente virtual que escreve copys de posts de mídias sociais em português."
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            'temperature': 1,
            'max_tokens': 2048,
            'top_p': 1,
            'frequency_penalty': 0,
            'presence_penalty': 0,
        }

        try:
            async with session.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data) as resp:
                if resp.status == 200:
                    response = await resp.json()
                    return response['choices'][0]['message']['content'].strip()
                else:
                    error_message = await resp.text()
                    print(f"Erro na API do OpenAI (GPT-3.5-turbo): {resp.status} - {error_message}")
                    return ''
        except Exception as e:
            print(f"Exceção ao chamar a API do OpenAI (GPT-3.5-turbo): {e}")
            return ''

class CopyManager:
    def __init__(self, source: CopySource = None):
        if source is None:
            self.sources = [ChatGPT4CopySource(), ChatGPT35CopySource()]
        else:
            self.sources = [source]

    async def get_copy(self, query: str, social_media: str, session: aiohttp.ClientSession) -> str:
        for source in self.sources:
            try:
                copy = await source.get_copy(query, social_media, session)
                if copy:
                    return copy
            except Exception as e:
                print(f"Erro ao gerar copy com {source.__class__.__name__}: {e}")
                continue
        return ''

    async def get_short_description(self, text: str, session: aiohttp.ClientSession) -> str:
        """
        Gera uma descrição curta de até 5 palavras para um texto.
        """
        prompt = f"Resuma o seguinte texto em até 5 palavras:\n{text}"
        return await self.get_copy(prompt, "resumo", session)

    async def get_post_descriptions_bulk(self, context: str, session: aiohttp.ClientSession) -> str:
        """
        Gera descrições em massa para posts baseado no contexto fornecido.
        """
        prompt = f"Gere descrições para posts baseado no seguinte contexto:\n{context}\nResponda em formato JSON."
        return await self.get_copy(prompt, "bulk_descriptions", session)

    async def get_post_description(self, context: str, session: aiohttp.ClientSession) -> str:
        """
        Gera uma única descrição de post baseada no contexto fornecido.
        """
        prompt = f"Gere uma descrição para um post baseado no seguinte contexto:\n{context}"
        return await self.get_copy(prompt, "post_description", session)

    async def get_copys(self, query: str, social_media: str, session: aiohttp.ClientSession) -> list:
        copys = []
        for source in self.sources:
            for _ in range(3):  # Número de tentativas por fonte
                copy = await source.get_copy(query, social_media, session)
                if copy:
                    copys.append(copy)
        return copys
