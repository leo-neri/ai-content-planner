from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import os

class GeneratorViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['post'])
    def instagram(self, request):
        """
        Generate Instagram template based on provided data
        """
        try:
            title = request.data.get('title')
            description = request.data.get('description')
            image_url = request.data.get('imageUrl')

            # Aqui você pode adicionar sua lógica de geração de template
            # Por exemplo, usando o Pillow para manipulação de imagem
            
            return Response({
                'status': 'success',
                'message': 'Template generated successfully',
                'data': {
                    'title': title,
                    'description': description,
                    'image_url': image_url
                }
            })
        except Exception as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
