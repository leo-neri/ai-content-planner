# generator/views.py
import aiohttp
from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
import asyncio

from companies.models import Company
from content.models import ContentStrategy
from generator.forms import PostGenerationForm
from services.intelligence_service.managers.intelligence_manager import IntelligenceManager
from services.generation_service.generator_manager import GeneratorManager
from companies.utils.companies_dtos import CompanyBrandDTO


class GeneratorView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'generator/home.html')
