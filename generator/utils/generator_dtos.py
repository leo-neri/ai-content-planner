from companies.utils.companies_dtos import CompanyBrandDTO


class IdeasDto(object):
    templates: list
    images: list
    copys: list
    hashtags: list
    customer: CompanyBrandDTO
    social_media: str
    idea_type: str

    def __init__(self, templates: list, images: list, copys: list, hashtags: list, customer: CompanyBrandDTO,
                 social_media: str, idea_type: str):
        self.templates = templates
        self.images = images
        self.copys = copys
        self.hashtags = hashtags
        self.customer = customer
        self.social_media = social_media
        self.idea_type = idea_type