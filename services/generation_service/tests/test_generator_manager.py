from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from companies.utils.companies_dtos import CompanyBrandDTO
from generator.utils.generator_dtos import IdeasDto
from services.generation_service.generator_manager import GeneratorManager
from services.utils.enums import ErrorCodes

class GeneratorManagerTests(TestCase):
    def setUp(self):
        self.generator_manager = GeneratorManager()
        self.business_dto = CompanyBrandDTO(
            primary_color='#FFFFFF',
            secondary_color='#000000',
            brand_message='Test Brand Message',
            description='Test business description.'
        )
        self.session = AsyncMock()

    @patch('services.generation_service.generator_manager.GeneratorManager.get_templates', return_value=['template1', 'template2'])
    @patch('services.generation_service.generator_manager.GeneratorManager.get_images', new_callable=AsyncMock)
    @patch('services.generation_service.generator_manager.GeneratorManager.get_copys', new_callable=AsyncMock)
    def test_get_posts_ideas_success(self, mock_get_copys, mock_get_images, mock_get_templates):
        # Arrange
        mock_get_images.return_value = ['image1.jpg', 'image2.jpg']
        mock_get_copys.return_value = ['Copy1', 'Copy2']
        mock_hashtags = ['#hashtag1 #hashtag2 #hashtag3']

        # Act
        posts_ideas = asyncio.run(
            self.generator_manager.get_posts_ideas(
                business_dto=self.business_dto,
                post_description='Test post description',
                social_media='Instagram',
                idea_type='image',
                session=self.session
            )
        )

        # Assert
        self.assertIsInstance(posts_ideas, IdeasDto)
        self.assertEqual(posts_ideas.templates, ['template1', 'template2'])
        self.assertEqual(posts_ideas.images, ['image1.jpg', 'image2.jpg'])
        self.assertEqual(posts_ideas.copys, ['Copy1', 'Copy2'])
        self.assertEqual(posts_ideas.hashtags, ['#hashtag1 #hashtag2 #hashtag3'])
        mock_get_templates.assert_called_once_with(social_media='Instagram')
        mock_get_images.assert_awaited_once_with('Test post description', self.session)
        mock_get_copys.assert_awaited_once_with('Test post description', 'Instagram', self.session)

    @patch('services.generation_service.generator_manager.GeneratorManager.get_templates', return_value=['template1', 'template2'])
    @patch('services.generation_service.generator_manager.GeneratorManager.get_images', new_callable=AsyncMock)
    @patch('services.generation_service.generator_manager.GeneratorManager.get_copys', new_callable=AsyncMock)
    def test_get_posts_ideas_description_cannot_be_blank(self, mock_get_copys, mock_get_images, mock_get_templates):
        # Arrange
        mock_get_images.return_value = ErrorCodes.DESCRIPTIONCANNOTBEBLANK
        post_description = ''

        # Act
        posts_ideas = asyncio.run(
            self.generator_manager.get_posts_ideas(
                business_dto=self.business_dto,
                post_description=post_description,
                social_media='Instagram',
                idea_type='image',
                session=self.session
            )
        )

        # Assert
        self.assertEqual(posts_ideas, {'message': 'Post creation failed', 'code': ErrorCodes.POSTCREATIONFAILED})
        mock_get_images.assert_awaited_once_with('', self.session)
        mock_get_copys.assert_not_called()
        mock_get_templates.assert_called_once_with(social_media='Instagram')
