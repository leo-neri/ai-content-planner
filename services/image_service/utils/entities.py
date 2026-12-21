from datetime import datetime

from companies.utils.entities import CompanyEntity


class TemplateEntity(object):
    label: str
    file: str
    created_at: datetime

    def __init__(self, label: str, file: str, created_at: datetime, social_media: str):
        self.label = label
        self.file = file
        self.created_at = created_at
        self.social_media = social_media


class PostEntity(object):
    template: TemplateEntity
    image: str
    copy: str
    created_at: datetime
    hashtags: str
    customer: CompanyEntity
    social_media: str
    type: str

    def __init__(self, template: TemplateEntity, image: str, copy: str, created_at: datetime, hashtags: str, customer: CompanyEntity, social_media: str, type: str):
        self.template = template
        self.image = image
        self.copy = copy
        self.created_at = created_at
        self.hashtags = hashtags
        self.customer = customer
        self.social_media = social_media
        self.type = type

    def is_valid(self):
        if not self.image or not isinstance(self.image, list):
            return False
        if not all(isinstance(img, str) for img in self.image):
            return False
        if not self.copy or not isinstance(self.copy, str):
            return False
        if not self.template or not isinstance(self.template, str):
            return False
        return True


class CopyEntity(object):
    description: str

    def __init__(self, description: str):
        self.description = description


class ImageEntity(object):
    original_url: str
    tiny_url: str

    def __init__(self, original_url: str, tiny_url: str):
        self.original_url = original_url
        self.tiny_url = tiny_url
