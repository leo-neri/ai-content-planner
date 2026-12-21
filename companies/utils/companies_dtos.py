from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

from companies.utils.entities import CompanySize, CompanySocialMediaAccount, BrandVoice, Sector, CompanyEntity
from users.utils.entities import UserEntity


class SocialMediaGoal(Enum):
    BRAND_AWARENESS = "Brand Awareness"
    ENGAGEMENT = "Engagement"
    LEAD_GENERATION = "Lead Generation"
    SALES = "Sales"
    CUSTOMER_SERVICE = "Customer Service"

class ContentGoal(Enum):
    EDUCATE = "Educate"
    ENTERTAIN = "Entertain"
    INSPIRE = "Inspire"
    CONVERT = "Convert"
    BRAND_BUILDING = "Brand Building"

class PostingFrequency(Enum):
    DAILY = "Daily"
    WEEKLY = "Weekly"
    BIWEEKLY = "Bi-weekly"
    MONTHLY = "Monthly"

placeholder_user = UserEntity(username="johndoe", email="johndoe@gmail.com", password='12345678')

@dataclass
class CompanyDTO:
    owner: UserEntity
    name: str
    description: str
    primary_color: str
    secondary_color: str
    brand_message: str
    social_media_goals: List[SocialMediaGoal]
    sector: Sector
    size: CompanySize
    main_products: str
    mission: str
    target_audience: str
    target_age_min: int
    target_age_max: int
    social_media: List[CompanySocialMediaAccount]
    brand_voice: BrandVoice
    main_challenges: List[str]
    content_goals: List[ContentGoal]
    posting_frequency: PostingFrequency
    additional_info: Optional[str] = None

    def to_domain(self) -> CompanyEntity:
        return CompanyEntity(
            owner=self.owner,
            name=self.name,
            description=self.description,
            sector=self.sector,
            size=self.size,
            mission=self.mission,
            main_products_services=self.main_products,
            target_audience=self.target_audience,
            target_age_min=self.target_age_min,
            target_age_max=self.target_age_max,
            primary_color=self.primary_color,
            secondary_color=self.secondary_color,
            brand_message=self.brand_message,
            brand_voice=self.brand_voice,
            social_media_accounts=self.social_media,
            additional_info=self.additional_info
        )

@dataclass
class BrandDto:
    primary_color: str
    secondary_color: str
    brand_message: str
    description: str

    def to_domain(self) -> CompanyEntity:
        return CompanyEntity(
            owner=placeholder_user,  # Placeholder user
            name="",  # Placeholder name
            description=self.description,
            sector=Sector.OTHER,  # Default sector
            size=CompanySize.MICRO,  # Default size
            mission="",  # Placeholder mission
            main_products_services="",  # Placeholder main products/services
            target_audience="",  # Placeholder target audience
            target_age_min=0,  # Placeholder target age min
            target_age_max=100,  # Placeholder target age max
            primary_color=self.primary_color,
            secondary_color=self.secondary_color,
            brand_message=self.brand_message,
            brand_voice=BrandVoice.NEUTRAL  # Default brand voice
        )

def validate_color(color: str) -> bool:
    import re
    return bool(re.match(r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$', color))

# Função de validação para ser usada na criação dos DTOs
def validate_business_dto(business_dto: CompanyDTO):
    if not validate_color(business_dto.primary_color) or not validate_color(business_dto.secondary_color):
        raise ValueError("Invalid color format")
    if business_dto.target_age_min < 0 or business_dto.target_age_max < business_dto.target_age_min:
        raise ValueError("Invalid target age range")
    # Adicione outras validações conforme necessário

class CompanyBrandDTO(object):
    primary_color: str
    secondary_color: str
    brand_message: str
    description: str

    def __init__(self, primary_color: str, secondary_color: str, brand_message: str, description: str):
        self.primary_color = primary_color
        self.secondary_color = secondary_color
        self.brand_message = brand_message
        self.description = description

    def _to_domain(self) -> CompanyEntity:
        return CompanyEntity(
            owner=placeholder_user,  # Placeholder user
            name="Company",  # Placeholder name
            description=self.description,
            sector=Sector.OTHER,  # Default sector
            size=CompanySize.MICRO,  # Default size
            mission="",  # Placeholder mission
            main_products_services="",  # Placeholder main products/services
            target_audience="",  # Placeholder target audience
            target_age_min=0,  # Placeholder target age min
            target_age_max=100,  # Placeholder target age max
            primary_color=self.primary_color,
            secondary_color=self.secondary_color,
            brand_message=self.brand_message,
            brand_voice=BrandVoice.NEUTRAL  # Default brand voice
        )

