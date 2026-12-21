# canva/views.py

import base64
import json
import time
import requests
import io
from PIL import Image
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from canva.canva_manager import CanvaManager

canva_manager = CanvaManager()


# Mover a função process_thumbnail para fora das classes para poder ser reutilizada
def process_thumbnail(image_url):
    try:
        # Download da imagem
        response = requests.get(image_url)
        if response.status_code != 200:
            return image_url
        
        # Converte a resposta em uma imagem PIL
        img = Image.open(io.BytesIO(response.content))
        
        # Converte para RGBA se não estiver nesse formato
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Obtém os dados da imagem
        data = img.getdata()
        
        # Substitui pixels #555555 por transparente
        newData = []
        for item in data:
            # Se o pixel for #555555 (85, 85, 85 em RGB)
            if item[0] == 85 and item[1] == 85 and item[2] == 85:
                newData.append((85, 85, 85, 0))  # Torna transparente
            else:
                newData.append(item)
        
        # Aplica os novos dados à imagem
        img.putdata(newData)
        
        # Salva a imagem em um buffer
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Converte para base64
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f'data:image/png;base64,{img_str}'
        
    except Exception as e:
        print(f"Erro ao processar imagem: {str(e)}")
        return image_url


class CanvaDesignsView(LoginRequiredMixin, View):
    def get(self, request):
        is_authenticated = 'canvaToken' in request.session
        context = {
            'is_authenticated': is_authenticated,
            'CANVA_CLIENT_ID': settings.CANVA_CLIENT_ID,
            'CANVA_REDIRECT_URI': settings.CANVA_REDIRECT_URI,
        }
        return render(request, 'canva/designs.html', context)


class CanvaLogoutView(LoginRequiredMixin, View):
    def post(self, request):
        request.session.pop('canvaToken', None)
        request.session.pop('canvaRefreshToken', None)
        request.session.pop('canvaTokenExpiration', None)
        return redirect('designs')


@method_decorator(csrf_exempt, name='dispatch')
class OAuthRedirectView(View):
    def get(self, request):
        # Lidar com o redirecionamento inicial do Canva
        code = request.GET.get('code')
        state = request.GET.get('state')

        # Aqui você pode verificar o state se necessário

        # Renderizar uma página que fará uma requisição POST para esta mesma view
        return render(request, 'canva/oauth_callback.html', {'code': code})

    def post(self, request):
        # Lidar com a troca do código por um token
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            data = request.POST

        code = data.get('code')
        code_verifier = data.get('codeVerifier')

        if not code or not code_verifier:
            return JsonResponse({"error": "Missing code or code_verifier"}, status=400)

        token_url = "https://api.canva.com/rest/v1/oauth/token"
        client_credentials = f"{settings.CANVA_CLIENT_ID}:{settings.CANVA_CLIENT_SECRET}"
        encoded_credentials = base64.b64encode(client_credentials.encode()).decode()

        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        token_data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": settings.CANVA_REDIRECT_URI,
            "code_verifier": code_verifier
        }

        response = requests.post(token_url, headers=headers, data=token_data)

        if response.status_code == 200:
            token_data = response.json()
            # Salvar o token na sessão
            request.session['canvaToken'] = token_data['access_token']
            request.session['canvaRefreshToken'] = token_data['refresh_token']
            request.session['canvaTokenExpiration'] = int(time.time()) + token_data['expires_in']
            return JsonResponse(token_data)
        else:
            return JsonResponse({"error": "Failed to obtain access token"}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class IntrospectTokenView(View):
    def post(self, request):
        data = request.POST
        token = data.get('token')

        if not token:
            return JsonResponse({"error": "No token provided"}, status=400)

        introspect_url = "https://api.canva.com/rest/v1/oauth/introspect"
        client_credentials = f"{settings.CANVA_CLIENT_ID}:{settings.CANVA_CLIENT_SECRET}"
        encoded_credentials = base64.b64encode(client_credentials.encode()).decode()

        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        introspect_data = {
            "token": token
        }

        response = requests.post(introspect_url, headers=headers, data=introspect_data)
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse({"error": "Failed to introspect token"}, status=response.status_code)

    def get(self, request):
        return JsonResponse({"error": "Invalid request method"}, status=405)


@method_decorator(csrf_exempt, name='dispatch')
class RefreshTokenView(View):
    def post(self, request):
        data = request.POST
        grant_type = data.get('grant_type')
        refresh_token = data.get('refresh_token')

        if grant_type != 'refresh_token' or not refresh_token:
            return JsonResponse({"error": "Invalid grant_type or missing refresh_token"}, status=400)

        token_url = "https://api.canva.com/rest/v1/oauth/token"
        client_credentials = f"{settings.CANVA_CLIENT_ID}:{settings.CANVA_CLIENT_SECRET}"
        encoded_credentials = base64.b64encode(client_credentials.encode()).decode()

        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }

        token_data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }

        response = requests.post(token_url, headers=headers, data=token_data)
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse({"error": "Failed to refresh access token"}, status=response.status_code)

    def get(self, request):
        return JsonResponse({"error": "Invalid request method"}, status=405)

class GetBrandTemplatesView(LoginRequiredMixin, View):
    def get(self, request):
        token = request.session.get('canvaToken')
        if not token:
            return JsonResponse({'error': 'Not authenticated with Canva'}, status=401)

        try:
            templates = canva_manager.list_brand_templates(token)
            return JsonResponse(templates, safe=False)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

class GetDesignsView(LoginRequiredMixin, View):
    def get(self, request):
        token = request.session.get('canvaToken')
        if not token:
            return JsonResponse({'error': 'Not authenticated with Canva'}, status=401)

        designs = canva_manager.get_all_designs(token)
        return JsonResponse(designs, safe=False)


class GetDesignsAllView(LoginRequiredMixin, View):
    def get(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({"error": "No authorization header provided"}, status=401)

        parts = auth_header.split()
        if parts[0].lower() != 'bearer':
            return JsonResponse({"error": "Authorization header must start with Bearer"}, status=401)
        elif len(parts) == 1:
            return JsonResponse({"error": "Token not found"}, status=401)
        elif len(parts) > 2:
            return JsonResponse({"error": "Authorization header must be Bearer token"}, status=401)

        token = parts[1]
        # try:
        designs = canva_manager.get_all_designs(token)
        return JsonResponse(designs)
        # except Exception as e:
        #     return JsonResponse({"error": str(e)}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class CreateDesignView(LoginRequiredMixin, View):
    def post(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({"error": "No authorization header provided"}, status=401)

        parts = auth_header.split()
        if parts[0].lower() != 'bearer':
            return JsonResponse({"error": "Authorization header must start with Bearer"}, status=401)
        elif len(parts) == 1:
            return JsonResponse({"error": "Token not found"}, status=401)
        elif len(parts) > 2:
            return JsonResponse({"error": "Authorization header must be Bearer token"}, status=401)

        token = parts[1]
        data = request.POST
        try:
            design = canva_manager.create_design(token, data)
            return JsonResponse(design)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    def get(self, request):
        return JsonResponse({"error": "Invalid request method"}, status=405)


@method_decorator(csrf_exempt, name='dispatch')
class ExportDesignView(LoginRequiredMixin, View):
    def post(self, request, design_id):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({"error": "No authorization header provided"}, status=401)

        parts = auth_header.split()
        if parts[0].lower() != 'bearer':
            return JsonResponse({"error": "Authorization header must start with Bearer"}, status=401)
        elif len(parts) == 1:
            return JsonResponse({"error": "Token not found"}, status=401)
        elif len(parts) > 2:
            return JsonResponse({"error": "Authorization header must be Bearer token"}, status=401)

        token = parts[1]
        data = request.POST
        try:
            export = canva_manager.export_design(token, design_id, data)
            return JsonResponse(export)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    def get(self, request, design_id):
        return JsonResponse({"error": "Invalid request method"}, status=405)
