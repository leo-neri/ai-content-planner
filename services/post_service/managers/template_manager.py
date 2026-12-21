from datetime import datetime

from content.utils.dtos import TemplateDto


class TemplateManager(object):

    @staticmethod
    def get_template(id: int, social_media: str):
        label = f'template{id}'
        file = 'https://png.pngtree.com/png-clipart/20220424/original/pngtree-aesthetic-instagram-post-template-png-image_7556399.png'
        created_at = datetime.now()
        template = TemplateDto(label, file, created_at, social_media=social_media)._to_domain()
        return template

    def get_templates(self, social_media: str):
        templates = []
        for i in range(1, 5):
            templates.append(self.get_template(i, social_media))
        return templates
