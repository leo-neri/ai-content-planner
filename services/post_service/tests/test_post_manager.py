from datetime import datetime

from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from companies.models import CompanySocialMediaAccount
from companies.utils.entities import BrandVoice, Sector, CompanySize
from services.post_service.managers.post_manager import PostManager
from companies.utils.companies_dtos import CompanyDTO, PostingFrequency, ContentGoal, SocialMediaGoal
from services.utils.enums import ErrorCodes
from content.utils.dtos import PostDTO
from social.models import SocialMediaPlatform
from users.utils.entities import UserEntity

# 1. Criação de um objeto UserEntity mockado
mock_user = UserEntity(
    username='testuser',
    email='testuser@example.com',
    password='securepassword123'
)

# 2. Definição de metas de mídia social (SocialMediaGoals)
social_media_goals = [
    SocialMediaGoal.BRAND_AWARENESS,
    SocialMediaGoal.ENGAGEMENT
]

# 3. Criação de contas de mídia social mockadas
# Primeiro, crie instâncias de SocialMediaPlatform necessárias
instagram_platform = SocialMediaPlatform(id=1, name='INSTAGRAM')
facebook_platform = SocialMediaPlatform(id=2, name='FACEBOOK')

social_media_accounts = [
    CompanySocialMediaAccount(
        platform=instagram_platform,
        handle='@testcompany',
        followers=1500,
        profile_url='https://www.instagram.com/testcompany',
        last_updated=datetime.now()
    ),
    CompanySocialMediaAccount(
        platform=facebook_platform,
        handle='Test Company',
        followers=800,
        profile_url='https://www.facebook.com/testcompany',
        last_updated=datetime.now()
    )
]

# 4. Definição de metas de conteúdo (ContentGoals)
content_goals = [
    ContentGoal.EDUCATE,
    ContentGoal.ENTERTAIN,
    ContentGoal.INSPIRE
]

# 5. Definição dos pilares de conteúdo (ContentPillars) se necessário
# Supondo que ContentPillar seja uma classe similar a ContentGoal
# content_pillars = [
#     ContentPillar(name='Education', description='Educational content', priority=1),
#     ContentPillar(name='Entertainment', description='Entertaining content', priority=2),
# ]

# 6. Definição das principais desafios (MainChallenges)
main_challenges = [
    'Increasing brand awareness',
    'Engaging with the target audience',
    'Creating consistent content'
]

# 7. Definição dos produtos principais (MainProducts)
main_products = 'Software Development, Digital Marketing, Consulting Services'

# 8. Definição da missão (Mission)
mission = 'To empower businesses through innovative software solutions and strategic digital marketing.'

# 9. Definição do público-alvo (TargetAudience)
target_audience = 'Small to medium-sized businesses in the technology and marketing sectors.'

# 10. Definição da faixa etária alvo (TargetAgeMin e TargetAgeMax)
target_age_min = 25
target_age_max = 45

# 11. Definição da voz da marca (BrandVoice)
brand_voice = BrandVoice.NEUTRAL

# 12. Definição da frequência de postagem (PostingFrequency)
posting_frequency = PostingFrequency.WEEKLY

# 13. Informação adicional (AdditionalInfo)
additional_info = 'This is a mock company used for unit testing purposes.'

class PostManagerTests(TestCase):
    def setUp(self):
        self.post_manager = PostManager()
        self.business_dto = CompanyDTO(
            owner=mock_user,
            name='Test Company',
            description='This is a test company for unit testing.',
            primary_color='#FF5733',
            secondary_color='#33C1FF',
            brand_message='Empowering your business with innovative solutions.',
            social_media_goals=social_media_goals,
            sector=Sector.TECH,
            size=CompanySize.SMALL,
            main_products=main_products,
            mission=mission,
            target_audience=target_audience,
            target_age_min=target_age_min,
            target_age_max=target_age_max,
            social_media=social_media_accounts,
            brand_voice=brand_voice,
            main_challenges=main_challenges,
            content_goals=content_goals,
            posting_frequency=posting_frequency,
            additional_info=additional_info
        )
        self.template = 'template1'
        self.session = AsyncMock()

    @patch('services.post_service.managers.post_manager.PostManager.get_template', return_value='template1')
    @patch('services.post_service.managers.post_manager.ImageManager.get_images', new_callable=AsyncMock)
    @patch('services.post_service.managers.post_manager.CopyManager.get_copy', new_callable=AsyncMock)
    def test_create_new_post_success(self, mock_get_copy, mock_get_images, mock_get_template):
        # Arrange
        mock_get_images.return_value = ['image1.jpg', 'image2.jpg']
        mock_get_copy.return_value = 'Test copy'
        post_description = 'Test post description'

        # Act
        post = asyncio.run(
            self.post_manager.create_new_post(
                business_dto=self.business_dto,
                template_id=1,
                post_description='post_description',
                social_media='Instagram',
                post_type='image'
            )
        )

        # Assert
        self.assertIsInstance(post, PostDTO)
        self.assertEqual(post.template, 'template1')
        self.assertEqual(post.image, ['image1.jpg', 'image2.jpg'])
        self.assertEqual(post.copy, 'Test copy')
        self.assertEqual(post.hashtags, '#hashtag1 #hashtag2 #hashtag3')
        mock_get_template.assert_called_once_with(id=1)
        mock_get_images.assert_awaited_once_with('Test post description')
        mock_get_copy.assert_awaited_once_with('Test post description', 'Instagram')

    @patch('services.post_service.managers.post_manager.PostManager.get_template', return_value='template1')
    @patch('services.post_service.managers.post_manager.ImageManager.get_images', new_callable=AsyncMock)
    @patch('services.post_service.managers.post_manager.CopyManager.get_copy', new_callable=AsyncMock)
    def test_create_new_post_description_blank(self, mock_get_copy, mock_get_images, mock_get_template):
        # Arrange
        mock_get_images.return_value = ErrorCodes.POSTCREATIONFAILED
        post_description = ''

        # Act
        post = asyncio.run(
            self.post_manager.create_new_post(
                business_dto=self.business_dto,
                template_id=1,
                post_description=post_description,
                social_media='Instagram',
                post_type='image'
            )
        )

        # Assert
        self.assertEqual(post, {'message': 'Post creation failed', 'code': ErrorCodes.POSTCREATIONFAILED})
        # mock_get_images.assert_awaited_once_with('')
        mock_get_copy.assert_not_called()
        mock_get_template.assert_called_once_with(id=1)
