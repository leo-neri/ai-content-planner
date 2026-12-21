from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from services.intelligence_service.managers.intelligence_manager import IntelligenceManager

class IntelligenceManagerTests(TestCase):
    def setUp(self):
        self.intelligence_manager = IntelligenceManager()

    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT4oIntelligenceSource.get_post_description', new_callable=AsyncMock)
    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT35IntelligenceSource.get_post_description', new_callable=AsyncMock)
    def test_get_post_description_returns_first_non_empty(self, mock_gpt35_get_post_description, mock_gpt4o_get_post_description):
        # Arrange
        mock_gpt4o_get_post_description.return_value = 'GPT-4o description'
        mock_gpt35_get_post_description.return_value = 'GPT-3.5 description'
        mock_session = AsyncMock()

        # Act
        description = asyncio.run(self.intelligence_manager.get_post_description('Test business', mock_session))

        # Assert
        self.assertEqual(description, 'GPT-4o description')
        mock_gpt4o_get_post_description.assert_awaited_once_with('Test business')
        mock_gpt35_get_post_description.assert_not_called()

    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT4oIntelligenceSource.get_post_description', new_callable=AsyncMock)
    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT35IntelligenceSource.get_post_description', new_callable=AsyncMock)
    def test_get_post_description_fallback_to_gpt35(self, mock_gpt35_get_post_description, mock_gpt4o_get_post_description):
        # Arrange
        mock_gpt4o_get_post_description.return_value = ''
        mock_gpt35_get_post_description.return_value = 'GPT-3.5 description'
        mock_session = AsyncMock()

        # Act
        description = asyncio.run(self.intelligence_manager.get_post_description('Test business', mock_session))

        # Assert
        self.assertEqual(description, 'GPT-3.5 description')
        mock_gpt4o_get_post_description.assert_awaited_once_with('Test business')
        mock_gpt35_get_post_description.assert_awaited_once_with('Test business')

    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT4oIntelligenceSource.get_post_description', new_callable=AsyncMock)
    @patch('services.intelligence_service.managers.intelligence_manager.ChatGPT35IntelligenceSource.get_post_description', new_callable=AsyncMock)
    def test_get_post_description_all_sources_empty(self, mock_gpt35_get_post_description, mock_gpt4o_get_post_description):
        # Arrange
        mock_gpt4o_get_post_description.return_value = ''
        mock_gpt35_get_post_description.return_value = ''
        mock_session = AsyncMock()

        # Act
        description = asyncio.run(self.intelligence_manager.get_post_description('Test business', mock_session))

        # Assert
        self.assertEqual(description, 'business')
        mock_gpt4o_get_post_description.assert_awaited_once_with('Test business')
        mock_gpt35_get_post_description.assert_awaited_once_with('Test business')
