from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from services.copy_service.managers.copy_manager import CopyManager

class CopyManagerTests(TestCase):
    def setUp(self):
        self.copy_manager = CopyManager()

    @patch('services.copy_service.managers.copy_manager.ChatGPT4CopySource.get_copy', new_callable=AsyncMock)
    @patch('services.copy_service.managers.copy_manager.ChatGPT35CopySource.get_copy', new_callable=AsyncMock)
    def test_get_copy_returns_first_non_empty_copy(self, mock_gpt35_get_copy, mock_gpt4_get_copy):
        # Arrange
        mock_gpt4_get_copy.return_value = 'GPT-4 Copy'
        mock_gpt35_get_copy.return_value = 'GPT-3.5 Copy'
        mock_session = AsyncMock()

        # Act
        copy = asyncio.run(self.copy_manager.get_copy('Test description', 'Instagram', mock_session))

        # Assert
        self.assertEqual(copy, 'GPT-4 Copy')
        mock_gpt4_get_copy.assert_awaited_once_with('Test description', 'Instagram', mock_session)
        mock_gpt35_get_copy.assert_not_called()

    @patch('services.copy_service.managers.copy_manager.ChatGPT4CopySource.get_copy', new_callable=AsyncMock)
    @patch('services.copy_service.managers.copy_manager.ChatGPT35CopySource.get_copy', new_callable=AsyncMock)
    def test_get_copy_falls_back_to_gpt35_when_gpt4_empty(self, mock_gpt35_get_copy, mock_gpt4_get_copy):
        # Arrange
        mock_gpt4_get_copy.return_value = ''
        mock_gpt35_get_copy.return_value = 'GPT-3.5 Copy'
        mock_session = AsyncMock()

        # Act
        copy = asyncio.run(self.copy_manager.get_copy('Test description', 'Instagram', mock_session))

        # Assert
        self.assertEqual(copy, 'GPT-3.5 Copy')
        mock_gpt4_get_copy.assert_awaited_once_with('Test description', 'Instagram', mock_session)
        mock_gpt35_get_copy.assert_awaited_once_with('Test description', 'Instagram', mock_session)

    @patch('services.copy_service.managers.copy_manager.ChatGPT4CopySource.get_copy', new_callable=AsyncMock)
    @patch('services.copy_service.managers.copy_manager.ChatGPT35CopySource.get_copy', new_callable=AsyncMock)
    def test_get_copy_returns_empty_when_all_sources_empty(self, mock_gpt35_get_copy, mock_gpt4_get_copy):
        # Arrange
        mock_gpt4_get_copy.return_value = ''
        mock_gpt35_get_copy.return_value = ''
        mock_session = AsyncMock()

        # Act
        copy = asyncio.run(self.copy_manager.get_copy('Test description', 'Instagram', mock_session))

        # Assert
        self.assertEqual(copy, '')
        mock_gpt4_get_copy.assert_awaited_once_with('Test description', 'Instagram', mock_session)
        mock_gpt35_get_copy.assert_awaited_once_with('Test description', 'Instagram', mock_session)

    @patch('services.copy_service.managers.copy_manager.ChatGPT4CopySource.get_copy', new_callable=AsyncMock)
    @patch('services.copy_service.managers.copy_manager.ChatGPT35CopySource.get_copy', new_callable=AsyncMock)
    def test_get_copys_returns_multiple_copys(self, mock_gpt35_get_copy, mock_gpt4_get_copy):
        # Arrange
        mock_gpt4_get_copy.side_effect = ['GPT-4 Copy 1', 'GPT-4 Copy 2']
        mock_gpt35_get_copy.side_effect = ['GPT-3.5 Copy 1', 'GPT-3.5 Copy 2']
        mock_session = AsyncMock()

        # Act
        copys = asyncio.run(self.copy_manager.get_copys('Test description', 'Instagram', mock_session))

        # Assert
        expected_copys = ['GPT-4 Copy 1', 'GPT-4 Copy 2', 'GPT-3.5 Copy 1', 'GPT-3.5 Copy 2']
        self.assertEqual(copys, expected_copys)
        self.assertEqual(mock_gpt4_get_copy.await_count, 2)
        self.assertEqual(mock_gpt35_get_copy.await_count, 2)
