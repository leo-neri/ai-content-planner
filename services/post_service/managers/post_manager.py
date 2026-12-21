import aiohttp
from datetime import datetime

from companies.utils.companies_dtos import CompanyBrandDTO, CompanyDTO
from content.utils.dtos import PostDTO
from services.copy_service.managers.copy_manager import CopyManager
from services.image_service.managers.image_manager import ImageManager
from services.image_service.utils.entities import PostEntity
from services.post_service.managers.template_manager import TemplateManager
from services.utils.enums import ErrorCodes
from services.utils.exceptions import DescriptionCannotBeBlank


class PostManager(object):

    async def create_new_post(self, business_dto: CompanyDTO, template_id: int, post_description: str,
                              social_media: str, post_type: str):
        customer_brand = business_dto.to_domain()
        try:
            customer_brand.is_valid()
        except DescriptionCannotBeBlank as e:
            return {'message': e.message, 'code': ErrorCodes.DESCRIPTIONCANNOTBEBLANK}

        session = aiohttp.ClientSession()
        try:
            template = self.get_template(id=template_id)
            image = await self.get_image(post_description)

            # Verificar se a imagem retornou um erro
            if isinstance(image, ErrorCodes):
                return {'message': 'Post creation failed', 'code': ErrorCodes.POSTCREATIONFAILED}

            copy = await self.get_copy(post_description, social_media)

            # Verificar se a cópia retornou um erro
            if isinstance(copy, ErrorCodes):
                return {'message': 'Post creation failed', 'code': ErrorCodes.POSTCREATIONFAILED}

            hashtags = '#hashtag1 #hashtag2 #hashtag3'
            created_at = datetime.now()
            post: PostEntity = PostDTO(template, image, copy, created_at, hashtags, customer_brand, social_media,
                                       post_type).to_domain()

            if post.is_valid():
                return post
            else:
                return {'message': 'Post is invalid', 'code': ErrorCodes.POSTCREATIONFAILED}

        except Exception as e:
            # Capturar qualquer outra exceção e retornar um erro genérico
            return {'message': 'Post creation failed', 'code': ErrorCodes.POSTCREATIONFAILED}

        finally:
            await session.close()

    @staticmethod
    async def get_image(description: str):
        if description == '':
            return ErrorCodes.DESCRIPTIONCANNOTBEBLANK
        manager = ImageManager()
        session = aiohttp.ClientSession()
        images = await manager.get_images(description)
        await session.close()
        if len(images) == 0:
            return ErrorCodes.NOIMAGESFOUND
        return images

    @staticmethod
    async def get_copy(query: str, social_media: str):
        if query == '':
            return ErrorCodes.DESCRIPTIONCANNOTBEBLANK
        manager = CopyManager()
        session = aiohttp.ClientSession()
        copy = await manager.get_copy(query, social_media)
        await session.close()
        if copy == '':
            return ErrorCodes.COPYNOTFOUND
        return copy

    @staticmethod
    def get_template(id: int):
        template = TemplateManager().get_template(id)
        return template