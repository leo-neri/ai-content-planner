import aiohttp

from companies.utils.companies_dtos import CompanyBrandDTO
from generator.utils.generator_dtos import IdeasDto
from services.copy_service.managers.copy_manager import CopyManager
from services.image_service.managers.image_manager import ImageManager
from services.utils.enums import ErrorCodes
from services.utils.exceptions import DescriptionCannotBeBlank



class GeneratorManager(object):

    async def get_posts_ideas(self, business_dto: CompanyBrandDTO, post_description: str, social_media: str,
                              idea_type: str, session: aiohttp.ClientSession):

        templates = self.get_templates(social_media=social_media)
        images = await self.get_images(post_description, session)
        copys = await self.get_copys(post_description, social_media, session)
        hashtags = ['#hashtag1 #hashtag2 #hashtag3']

        try:
            return IdeasDto(templates, images, copys, hashtags, business_dto, social_media, idea_type)
        except DescriptionCannotBeBlank as e:
            return {'message': e.message, 'code': ErrorCodes.POSTCREATIONFAILED}

    async def get_copys(self, query: str, social_media: str, session: aiohttp.ClientSession):
        manager = CopyManager()
        copys = await manager.get_copys(query, social_media, session)
        return copys

    @staticmethod
    async def get_images(description: str, session: aiohttp.ClientSession):
        """
        Obtém imagens baseadas na descrição fornecida.

        :param description: Descrição para busca de imagens.
        :param session: Sessão aiohttp para requisições assíncronas.
        :return: Lista de imagens ou código de erro.
        """
        if not description:
            return ErrorCodes.DESCRIPTIONCANNOTBEBLANK
        manager = ImageManager()
        images = await manager.get_images(description, session)
        if not images:
            return ErrorCodes.NOIMAGESFOUND
        return images

    @staticmethod
    def get_templates(social_media: str):
        """
        Obtém templates baseados na plataforma de mídia social.

        :param social_media: Plataforma de mídia social.
        :return: Lista de URLs de templates.
        """
        # Aqui você pode integrar com TemplateManager se necessário
        templates = [
            'https://png.pngtree.com/png-clipart/20220424/original/pngtree-aesthetic-instagram-post-template-png-image_7556399.png',
            'https://png.pngtree.com/png-clipart/20220424/original/pngtree-aesthetic-instagram-post-template-png-image_7556399.png'
        ]
        return templates
