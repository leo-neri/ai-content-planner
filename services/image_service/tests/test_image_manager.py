from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from services.image_service.managers.image_manager import ImageManager
from services.utils.enums import ErrorCodes
from content.utils.dtos import ImageDto

class ImageManagerTests(TestCase):
    def setUp(self):
        self.image_manager = ImageManager()

    @patch('services.image_service.managers.image_manager.PexelsImageSource.get_images', new_callable=AsyncMock)
    @patch('services.image_service.managers.image_manager.UnsplashImageSource.get_images', new_callable=AsyncMock)
    def test_get_images_success(self, mock_unsplash_get_images, mock_pexels_get_images):
        # Arrange
        mock_pexels_get_images.return_value = [ImageDto('https://pexels.com/image1.jpg', 'https://pexels.com/tiny1.jpg')]
        mock_unsplash_get_images.return_value = [ImageDto('https://unsplash.com/image1.jpg', 'https://unsplash.com/tiny1.jpg')]
        mock_session = AsyncMock()

        # Act
        images = asyncio.run(self.image_manager.get_images('Test description', mock_session))

        # Assert
        expected_images = [
            ImageDto('https://pexels.com/image1.jpg', 'https://pexels.com/tiny1.jpg'),
            ImageDto('https://unsplash.com/image1.jpg', 'https://unsplash.com/tiny1.jpg')
        ]
        self.assertEqual(images, expected_images)
        mock_pexels_get_images.assert_awaited_once_with('Test description', mock_session)
        mock_unsplash_get_images.assert_awaited_once_with('Test description', mock_session)

    @patch('services.image_service.managers.image_manager.PexelsImageSource.get_images', new_callable=AsyncMock)
    @patch('services.image_service.managers.image_manager.UnsplashImageSource.get_images', new_callable=AsyncMock)
    def test_get_images_no_images_found(self, mock_unsplash_get_images, mock_pexels_get_images):
        # Arrange
        mock_pexels_get_images.return_value = []
        mock_unsplash_get_images.return_value = []
        mock_session = AsyncMock()

        # Act
        images = asyncio.run(self.image_manager.get_images('Test description', mock_session))

        # Assert
        self.assertEqual(images, [])
        mock_pexels_get_images.assert_awaited_once_with('Test description', mock_session)
        mock_unsplash_get_images.assert_awaited_once_with('Test description', mock_session)

    def test_get_images_description_blank(self):
        # Arrange
        mock_session = AsyncMock()

        # Act
        images = asyncio.run(self.image_manager.get_images('', mock_session))

        # Assert
        self.assertEqual(images, ErrorCodes.DESCRIPTIONCANNOTBEBLANK)
