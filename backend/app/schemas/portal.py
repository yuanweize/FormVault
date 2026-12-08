"""
Pydantic schemas for the customer-facing insurance portal showcase.
"""

from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict


class InsuranceCompanyShowcaseSchema(BaseModel):
    id: int
    name: str
    code: str
    logo_url: Optional[str] = None
    rating: str
    website: Optional[str] = None
    description: Optional[str] = None
    display_order: int

    model_config = ConfigDict(from_attributes=True)


class InsurancePlanShowcaseSchema(BaseModel):
    id: int
    company_id: int
    company_name: str
    company_code: str
    name: str
    category: str
    price_amount: float
    currency: str
    billing_period: str
    coverage_summary: str
    badge: Optional[str] = None
    target_audience: Optional[str] = None
    features: Optional[str] = None
    is_featured: bool
    display_order: int

    model_config = ConfigDict(from_attributes=True)


class AgencyBannerShowcaseSchema(BaseModel):
    id: int
    title: str
    subtitle: Optional[str] = None
    tag: str
    link_url: Optional[str] = None
    button_text: str
    display_order: int

    model_config = ConfigDict(from_attributes=True)


class PortalShowcaseResponseSchema(BaseModel):
    success: bool = True
    banners: List[AgencyBannerShowcaseSchema]
    companies: List[InsuranceCompanyShowcaseSchema]
    plans: List[InsurancePlanShowcaseSchema]


class PortalPublicConfigSchema(BaseModel):
    success: bool = True
    site_title: str
    site_description: Optional[str] = None
    site_icon_url: str = "/favicon.svg"
    support_email: str
    broker_legal_disclosure: Optional[str] = (
        "HKTSE s.r.o. (IČO: 10858032) technical platform in authorized cooperation with České pojištění a.s. (ČNB registered intermediary)."
    )
    production_ingress_name: Optional[str] = "Cloudflare Tunnel"
    primary_domain: Optional[str] = "insure.hktse.eu.org"
    secondary_domain: Optional[str] = "pojisteni.hktse.eu.org"
    crisp_website_id: Optional[str] = None
    crisp_custom_color: Optional[str] = "blue"
    crisp_position: Optional[str] = "right"
    form_profile_config: Optional[str] = None
    features_config: Optional[str] = None

    # Regulatory Scope & Entity Identity (tipař / makléř)
    business_scope_mode: str = "LEAD_ONLY"
    operator_legal_name: str = "HKTSE s.r.o."
    operator_ico: str = "10858032"
    operator_role: str = "tipar"
    operator_website_url: str = "https://hktse.eu.org"
    partner_name: Optional[str] = "České pojištění a.s."
    partner_ico: Optional[str] = "24729007"
    partner_role: Optional[str] = "makler"
    partner_cnb_id: Optional[str] = "24729007"
    partner_website_url: Optional[str] = "https://ceskepojisteni.cz"
    relationship_status: str = "VERIFIED"
    public_wording_approved: bool = False
    workflow_scope_status: str = "LEAD_ONLY_CONFIRMED"
    non_lead_modes_enabled: bool = False
    dpa_status: str = "VERIFIED"
    lead_only_fallback_url: Optional[str] = None
    capabilities: Optional[dict] = None

    # Document intake & verification settings
    document_intake_policy: str = "DISABLED"
    passport_required: bool = False
    study_proof_required: bool = False
    accepted_study_proof_types: Optional[str] = (
        '["confirmation_of_study", "student_id", "isic"]'
    )
    turnstile_enabled: bool = False
    turnstile_site_key: Optional[str] = None
    contact_verification_mode: str = "NONE"

    model_config = ConfigDict(from_attributes=True)


class CrispVerifyRequestSchema(BaseModel):
    website_id: str


class CrispVerifyResponseSchema(BaseModel):
    valid: bool
    is_valid: Optional[bool] = None
    message: str
    website_name: Optional[str] = None
    domain: Optional[str] = None
    website_domain: Optional[str] = None
    online: Optional[bool] = None
    operators_count: Optional[int] = 0
    operator_count: Optional[int] = 0

    def model_post_init(self, __context: Any) -> None:
        if self.is_valid is None:
            self.is_valid = self.valid
        if not self.website_domain and self.domain:
            self.website_domain = self.domain
        if not self.domain and self.website_domain:
            self.domain = self.website_domain
        if (
            self.operator_count is None or self.operator_count == 0
        ) and self.operators_count:
            self.operator_count = self.operators_count
        if (
            self.operators_count is None or self.operators_count == 0
        ) and self.operator_count:
            self.operators_count = self.operator_count


class GDPRRequestSchema(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    email: str
    request_type: str  # access, rectification, erasure, portability
    reference_number: Optional[str] = None
    details: Optional[str] = None


class GDPRResponseSchema(BaseModel):
    success: bool = True
    ticket_id: str
    message: str


# Case-insensitive aliases
GdprRequestSchema = GDPRRequestSchema
GdprResponseSchema = GDPRResponseSchema
