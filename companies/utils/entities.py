from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from enum import Enum

from services.utils.exceptions import DescriptionCannotBeBlank
from users.utils.entities import UserEntity


class Sector(Enum):
    TECH = "Tecnologia"
    HEALTH = "Saúde"
    EDU = "Educação"
    RETAIL = "Varejo"
    SERVICE = "Serviços"
    OTHER = "Outro"

class CompanySize(Enum):
    MICRO = "1-10 funcionários"
    SMALL = "11-50 funcionários"
    MEDIUM = "51-200 funcionários"
    LARGE = "201+ funcionários"

class BrandVoice(Enum):
    VERY_FORMAL = 1
    FORMAL = 2
    NEUTRAL = 3
    INFORMAL = 4
    VERY_INFORMAL = 5

@dataclass
class SocialMediaPlatform:
    id: int
    name: str

@dataclass
class User:
    id: int
    username: str

@dataclass
class CompanySocialMediaAccount:
    platform: SocialMediaPlatform
    handle: str
    followers: Optional[int] = None
    profile_url: Optional[str] = None
    last_updated: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        if not isinstance(self.platform, SocialMediaPlatform):
            raise ValueError("platform must be an instance of SocialMediaPlatform")

@dataclass
class CompanyEntity:
    owner: UserEntity
    name: str
    description: str
    sector: Sector
    size: CompanySize
    mission: str
    main_products_services: str
    target_audience: str
    target_age_min: int
    target_age_max: int
    primary_color: str
    secondary_color: str
    brand_message: str
    brand_voice: BrandVoice
    vision: Optional[str] = None
    values: Optional[str] = None
    social_media_accounts: List[CompanySocialMediaAccount] = field(default_factory=list)
    logo: Optional[str] = None
    website: Optional[str] = None
    founded_year: Optional[int] = None
    additional_info: Optional[str] = None

    def __post_init__(self):
        if not isinstance(self.owner, UserEntity):
            raise ValueError("owner must be an instance of User")
        if not isinstance(self.sector, Sector):
            raise ValueError("sector must be an instance of Sector")
        if not isinstance(self.size, CompanySize):
            raise ValueError("size must be an instance of CompanySize")
        if not isinstance(self.brand_voice, BrandVoice):
            raise ValueError("brand_voice must be an instance of BrandVoice")
        if not self.name or len(self.name) > 100:
            raise ValueError("name must be non-empty and not exceed 100 characters")
        if self.target_age_min < 0 or self.target_age_max < self.target_age_min:
            raise ValueError("Invalid target age range")
        if not self._is_valid_color(self.primary_color) or not self._is_valid_color(self.secondary_color):
            raise ValueError("Invalid color format")

    @staticmethod
    def _is_valid_color(color: str) -> bool:
        import re
        return bool(re.match(r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$', color))

    def add_social_media_account(self, account: CompanySocialMediaAccount):
        if not isinstance(account, CompanySocialMediaAccount):
            raise ValueError("account must be an instance of CompanySocialMediaAccount")
        self.social_media_accounts.append(account)

    def is_valid(self):
        if not self.description or not self.description.strip():
            raise DescriptionCannotBeBlank('A description cannot be blank')

        # Adicione outras validações conforme necessário
        return True

    def __str__(self):
        return self.name