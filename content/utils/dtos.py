from datetime import datetime

from companies.utils.entities import CompanyEntity
from services.image_service.utils.entities import TemplateEntity, PostEntity, CopyEntity, ImageEntity


class TemplateDto(object):
    label: str
    file: str
    created_at: datetime
    social_media: str

    def __init__(self, label: str, file: str, created_at: datetime, social_media: str):
        self.label = label
        self.file = file
        self.created_at = created_at
        self.social_media = social_media

    def _to_domain(self) -> TemplateEntity:
        return TemplateEntity(self.label, self.file, self.created_at, self.social_media)


class PostDTO(object):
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

    def to_domain(self) -> PostEntity:
        return PostEntity(self.template, self.image, self.copy, self.created_at, self.hashtags, self.customer, self.social_media, self.type)


class CopyDto(object):
    description: str

    def __init__(self, description: str):
        self.description = description

    def _to_domain(self) -> CopyEntity:
        return CopyEntity(self.description)


class ImageDto(object):
    original_url: str
    tiny_url: str

    def __init__(self, original_url: str, tiny_url: str):
        self.original_url = original_url
        self.tiny_url = tiny_url

    def _to_domain(self) -> ImageEntity:
        return ImageEntity(self.original_url, self.tiny_url)

