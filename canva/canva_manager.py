import requests
from django.conf import settings
import io
from PIL import Image
import base64

class CanvaManager:
    def __init__(self):
        self.base_url = settings.CANVA_API_BASE_URL

    @staticmethod
    def _process_thumbnail(image_url):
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
            data = img.getdata()
            newData = []
            for item in data:
                if item[0] == 85 and item[1] == 85 and item[2] == 80:
                    newData.append((85, 85, 80, 0))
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

    def get_all_designs(self, access_token):
        headers = self._get_headers(access_token)
        response = requests.get(f'{self.base_url}/v1/designs', headers=headers)
        response.raise_for_status()
        designs = response.json()
        
        # Processa as thumbnails dos designs
        for design in designs:
            if 'thumbnail' in design and 'url' in design['thumbnail']:
                design['thumbnail']['url'] = self._process_thumbnail(design['thumbnail']['url'])
        
        return designs

    def list_brand_templates(self, access_token):
        headers = self._get_headers(access_token)
        response = requests.get(f'{self.base_url}/v1/brand-templates', headers=headers)
        response.raise_for_status()
        templates = response.json()
        
        # Processa as thumbnails dos templates
        for template in templates['items']:
            if 'thumbnail' in template and 'url' in template['thumbnail']:
                template['thumbnail']['url'] = self._process_thumbnail(template['thumbnail']['url'])
        
        return templates

    def create_design(self, access_token, design_data):
        headers = self._get_headers(access_token)
        response = requests.post(f'{self.base_url}/v1/designs', json=design_data, headers=headers)
        response.raise_for_status()
        return response.json()

    def export_design(self, access_token, design_id, data):
        headers = self._get_headers(access_token)
        response = requests.post(f'{self.base_url}/v1/exports', json={
            "design_id": design_id,
            "format": data["format"]
        }, headers=headers)
        response.raise_for_status()
        return response.json()

    def _get_headers(self, access_token):
        return {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }