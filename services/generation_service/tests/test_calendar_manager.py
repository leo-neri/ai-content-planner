from django.test import TestCase
from unittest.mock import patch, AsyncMock
import asyncio

from services.generation_service.managers.calendar_manager import CalendarManager


class CalendarManagerTests(TestCase):
    def setUp(self):
        self.calendar_manager = CalendarManager()

    @patch('services.generation_service.managers.calendar_manager.IntelligenceManager.generate_content_calendar', new_callable=AsyncMock)
    async def test_generate_calendar_success(self, mock_generate_content_calendar):
        # Arrange
        mock_generate_content_calendar.return_value = {'calendar': 'Semana 1: ...\nSemana 2: ...'}

        # Act
        calendar = await self.calendar_manager.generate_calendar('Descrição do negócio de teste.', AsyncMock())

        # Assert
        self.assertIn('calendar', calendar)
        self.assertEqual(calendar['calendar'], 'Semana 1: ...\nSemana 2: ...')
        mock_generate_content_calendar.assert_awaited_once()

    @patch('services.generation_service.managers.calendar_manager.IntelligenceManager.generate_content_calendar', new_callable=AsyncMock)
    async def test_generate_calendar_failure(self, mock_generate_content_calendar):
        # Arrange
        mock_generate_content_calendar.return_value = {}

        # Act
        calendar = await self.calendar_manager.generate_calendar('Descrição inválida.', AsyncMock())

        # Assert
        self.assertEqual(calendar, {})
        mock_generate_content_calendar.assert_awaited_once()
