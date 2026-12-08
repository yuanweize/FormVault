"""
SQLAdmin view configurations for FormVault Admin Dashboard.

Provides organized, clean, and categorized views with proper naming,
FontAwesome icons, and comprehensive field customization.
Implements robust Role-Based Access Control (RBAC) and row-level tenant scoping:
  - Super Admin: Full system control.
  - Broker Agent: Handles all applications & plans.
  - Company Partner: Scoped strictly to designated Insurance Company (row-level isolation).
  - Compliance Auditor: Read-only access across applications & audit trails.
"""

import re
from sqladmin import ModelView
from wtforms.fields import PasswordField, SelectField
from passlib.context import CryptContext
from sqlalchemy import select, func
from starlette.requests import Request

from ..models.application import Application
from ..models.lead import LeadInquiry
from ..models.file import File
from ..models.email_export import EmailExport
from ..models.audit_log import AuditLog
from ..models.system import AdminUser, SystemConfig
from ..models.partner import InsuranceCompany, InsurancePlan, AgencyBanner
from ..models.compliance import (
    EvidenceRecord,
    ProductVersion,
    PriceBook,
    PriceRate,
    FormRecipe,
    LegalDocumentVersion,
    PartnerHandoffConsent,
    PrivacyRequest,
    SecurityIncident,
)
from .auth import get_current_admin

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ==========================================
# 1. Application Operations Category
# ==========================================


class ApplicationAdmin(ModelView, model=Application):
    name = "Application"
    name_plural = "Applications"
    category = "Application Operations"
    icon = "fa-solid fa-file-invoice"

    column_list = [
        Application.reference_number,
        Application.status,
        Application.first_name,
        Application.last_name,
        Application.company,
        Application.insurance_duration_months,
        Application.created_at,
    ]
    column_labels = {
        Application.reference_number: "Reference #",
        Application.status: "Status",
        Application.first_name: "First Name",
        Application.last_name: "Last Name",
        Application.company: "Assigned Underwriter",
        Application.insurance_duration_months: "Duration (Mo.)",
        Application.created_at: "Submitted At",
    }
    column_searchable_list = [
        Application.reference_number,
        Application.email,
        Application.first_name,
        Application.last_name,
        Application.passport_number,
    ]
    column_sortable_list = [
        Application.created_at,
        Application.status,
        Application.reference_number,
        Application.last_name,
    ]
    column_default_sort = ("created_at", True)

    form_columns = [
        Application.reference_number,
        Application.status,
        Application.company,
        Application.plan,
        Application.first_name,
        Application.last_name,
        Application.gender,
        Application.nationality,
        Application.date_of_birth,
        Application.place_of_birth,
        Application.passport_number,
        Application.passport_expiry_date,
        Application.passport_issued_by,
        Application.email,
        Application.phone,
        Application.address_street,
        Application.address_city,
        Application.address_zip_code,
        Application.insurance_commencement_date,
        Application.insurance_duration_months,
        Application.type_of_stay,
    ]

    # Row-Level Security: Filter list & counts for Insurance Company Partners
    def list_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(Application)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(Application.insurance_company_id == admin["company_id"])
        return stmt

    def count_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(func.count(Application.id)).select_from(Application)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(Application.insurance_company_id == admin["company_id"])
        return stmt

    # Object-Level Security: Verify company binding before allowing details or edit
    async def check_can_view_details(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        if admin["role"] == "company_partner":
            return model.insurance_company_id == admin.get("company_id")
        return True

    async def check_can_edit(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        if admin["role"] == "compliance_auditor":
            return False
        if admin["role"] == "company_partner":
            return model.insurance_company_id == admin.get("company_id")
        return True

    async def check_can_delete(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        return admin["role"] in ("super_admin", "broker_agent")

    async def check_can_create(self, request: Request) -> bool:
        admin = get_current_admin(request)
        return admin["role"] in ("super_admin", "broker_agent")


class LeadInquiryAdmin(ModelView, model=LeadInquiry):
    name = "Lead Inquiry"
    name_plural = "Lead Inquiries (Marketing & Attribution)"
    category = "Application Operations"
    icon = "fa-solid fa-bullhorn"

    column_list = [
        LeadInquiry.reference_number,
        LeadInquiry.status,
        LeadInquiry.first_name,
        LeadInquiry.last_name,
        LeadInquiry.date_of_birth,
        LeadInquiry.nationality,
        LeadInquiry.student_status,
        LeadInquiry.type_of_stay,
        LeadInquiry.requested_duration_months,
        LeadInquiry.email,
        LeadInquiry.phone,
        LeadInquiry.wechat_id,
        LeadInquiry.preferred_contact_method,
        LeadInquiry.preferred_language,
        LeadInquiry.utm_source,
        LeadInquiry.utm_campaign,
        LeadInquiry.referral_code,
        LeadInquiry.created_at,
    ]
    column_labels = {
        LeadInquiry.reference_number: "Reference #",
        LeadInquiry.status: "Status",
        LeadInquiry.first_name: "First Name",
        LeadInquiry.last_name: "Last Name",
        LeadInquiry.date_of_birth: "DOB",
        LeadInquiry.nationality: "Nationality",
        LeadInquiry.student_status: "Student?",
        LeadInquiry.type_of_stay: "Stay Type",
        LeadInquiry.requested_duration_months: "Duration (Mo.)",
        LeadInquiry.email: "Email",
        LeadInquiry.phone: "Phone",
        LeadInquiry.wechat_id: "WeChat ID",
        LeadInquiry.preferred_contact_method: "Preferred Contact",
        LeadInquiry.preferred_language: "Language",
        LeadInquiry.utm_source: "Traffic Source",
        LeadInquiry.utm_campaign: "Campaign",
        LeadInquiry.referral_code: "Referral Code",
        LeadInquiry.created_at: "Received At",
    }
    column_searchable_list = [
        LeadInquiry.reference_number,
        LeadInquiry.first_name,
        LeadInquiry.last_name,
        LeadInquiry.email,
        LeadInquiry.phone,
        LeadInquiry.wechat_id,
        LeadInquiry.utm_source,
        LeadInquiry.utm_campaign,
        LeadInquiry.referral_code,
    ]
    column_sortable_list = [
        LeadInquiry.created_at,
        LeadInquiry.status,
        LeadInquiry.reference_number,
        LeadInquiry.utm_source,
        LeadInquiry.utm_campaign,
        LeadInquiry.referral_code,
    ]
    column_default_sort = ("created_at", True)

    async def is_accessible(self, request: Request) -> bool:
        admin = get_current_admin(request)
        return admin["role"] in ("super_admin", "broker_agent", "compliance_auditor")

    async def check_can_create(self, request: Request) -> bool:
        return False  # Generated exclusively via public intake API

    async def check_can_edit(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        return admin["role"] in ("super_admin", "broker_agent")

    async def check_can_delete(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        return admin["role"] == "super_admin"


class FileAdmin(ModelView, model=File):
    name = "Uploaded Document"
    name_plural = "Uploaded Documents"
    category = "Application Operations"
    icon = "fa-solid fa-paperclip"

    column_list = [
        File.id,
        File.application_id,
        File.original_filename,
        File.file_type,
        File.file_size,
        File.created_at,
    ]
    column_labels = {
        File.id: "Document ID",
        File.application_id: "Application Ref",
        File.original_filename: "Filename",
        File.file_type: "Category",
        File.file_size: "File Size (Bytes)",
        File.created_at: "Uploaded At",
    }
    column_searchable_list = [File.original_filename, File.id, File.application_id]
    column_sortable_list = [File.created_at, File.file_size, File.file_type]
    column_default_sort = ("created_at", True)
    can_create = False  # Uploads happen via client API
    can_edit = False

    def list_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(File)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.join(Application).where(
                Application.insurance_company_id == admin["company_id"]
            )
        return stmt

    def count_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(func.count(File.id)).select_from(File)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.join(Application).where(
                Application.insurance_company_id == admin["company_id"]
            )
        return stmt

    async def check_can_delete(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        return admin["role"] in ("super_admin", "broker_agent")


class EmailExportAdmin(ModelView, model=EmailExport):
    name = "Email Export History"
    name_plural = "Email Export History"
    category = "Application Operations"
    icon = "fa-solid fa-envelope-circle-check"

    column_list = [
        EmailExport.id,
        EmailExport.application_id,
        EmailExport.recipient_email,
        EmailExport.status,
        EmailExport.created_at,
    ]
    column_labels = {
        EmailExport.id: "Export ID",
        EmailExport.application_id: "Application",
        EmailExport.recipient_email: "Recipient",
        EmailExport.status: "Delivery Status",
        EmailExport.created_at: "Dispatched At",
    }
    column_sortable_list = [EmailExport.created_at, EmailExport.status]
    column_default_sort = ("created_at", True)
    can_create = False
    can_edit = False
    can_delete = False

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")


# ==========================================
# 2. Broker & Partners Category
# ==========================================


class InsuranceCompanyAdmin(ModelView, model=InsuranceCompany):
    name = "Partner Company"
    name_plural = "Partner Companies"
    category = "Broker & Partners"
    icon = "fa-solid fa-building-shield"

    column_list = [
        InsuranceCompany.display_order,
        InsuranceCompany.name,
        InsuranceCompany.code,
        InsuranceCompany.rating,
        InsuranceCompany.is_active,
        InsuranceCompany.updated_at,
    ]
    column_labels = {
        InsuranceCompany.display_order: "Order",
        InsuranceCompany.name: "Company Name",
        InsuranceCompany.code: "Partner Code",
        InsuranceCompany.rating: "Accreditation / Rating",
        InsuranceCompany.is_active: "Active",
        InsuranceCompany.updated_at: "Last Modified",
    }
    column_searchable_list = [InsuranceCompany.name, InsuranceCompany.code]
    column_sortable_list = [
        InsuranceCompany.display_order,
        InsuranceCompany.name,
        InsuranceCompany.is_active,
    ]
    column_default_sort = ("display_order", False)
    form_columns = [
        InsuranceCompany.name,
        InsuranceCompany.code,
        InsuranceCompany.rating,
        InsuranceCompany.website,
        InsuranceCompany.logo_url,
        InsuranceCompany.description,
        InsuranceCompany.is_active,
        InsuranceCompany.display_order,
    ]

    def list_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(InsuranceCompany)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(InsuranceCompany.id == admin["company_id"])
        return stmt

    def count_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(func.count(InsuranceCompany.id)).select_from(InsuranceCompany)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(InsuranceCompany.id == admin["company_id"])
        return stmt

    async def check_can_create(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")

    async def check_can_delete(self, request: Request, model) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")

    async def check_can_edit(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        if admin["role"] == "compliance_auditor":
            return False
        if admin["role"] == "company_partner":
            return model.id == admin.get("company_id")
        return True


class InsurancePlanAdmin(ModelView, model=InsurancePlan):
    name = "Insurance Plan"
    name_plural = "Insurance Plans"
    category = "Broker & Partners"
    icon = "fa-solid fa-layer-group"

    column_list = [
        InsurancePlan.display_order,
        InsurancePlan.name,
        InsurancePlan.company,
        InsurancePlan.category,
        InsurancePlan.price_amount,
        InsurancePlan.currency,
        InsurancePlan.badge,
        InsurancePlan.is_featured,
        InsurancePlan.is_active,
    ]
    column_labels = {
        InsurancePlan.display_order: "Order",
        InsurancePlan.name: "Plan Name",
        InsurancePlan.company: "Provider",
        InsurancePlan.category: "Category",
        InsurancePlan.price_amount: "Price",
        InsurancePlan.currency: "Currency",
        InsurancePlan.badge: "Badge Tag",
        InsurancePlan.is_featured: "Featured",
        InsurancePlan.is_active: "Active",
    }
    column_searchable_list = [
        InsurancePlan.name,
        InsurancePlan.category,
        InsurancePlan.badge,
    ]
    column_sortable_list = [
        InsurancePlan.display_order,
        InsurancePlan.price_amount,
        InsurancePlan.is_active,
    ]
    column_default_sort = ("display_order", False)
    form_columns = [
        InsurancePlan.company,
        InsurancePlan.name,
        InsurancePlan.category,
        InsurancePlan.price_amount,
        InsurancePlan.currency,
        InsurancePlan.billing_period,
        InsurancePlan.coverage_summary,
        InsurancePlan.badge,
        InsurancePlan.target_audience,
        InsurancePlan.features,
        InsurancePlan.is_featured,
        InsurancePlan.is_active,
        InsurancePlan.display_order,
    ]

    def list_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(InsurancePlan)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(InsurancePlan.company_id == admin["company_id"])
        return stmt

    def count_query(self, request: Request):
        admin = get_current_admin(request)
        stmt = select(func.count(InsurancePlan.id)).select_from(InsurancePlan)
        if admin["role"] == "company_partner" and admin.get("company_id"):
            stmt = stmt.where(InsurancePlan.company_id == admin["company_id"])
        return stmt

    async def check_can_create(self, request: Request) -> bool:
        return get_current_admin(request)["role"] != "compliance_auditor"

    async def check_can_edit(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        if admin["role"] == "compliance_auditor":
            return False
        if admin["role"] == "company_partner":
            return model.company_id == admin.get("company_id")
        return True

    async def check_can_delete(self, request: Request, model) -> bool:
        admin = get_current_admin(request)
        if admin["role"] == "compliance_auditor":
            return False
        if admin["role"] == "company_partner":
            return model.company_id == admin.get("company_id")
        return True


class AgencyBannerAdmin(ModelView, model=AgencyBanner):
    name = "Portal Banner"
    name_plural = "Portal Banners"
    category = "Broker & Partners"
    icon = "fa-solid fa-bullhorn"

    column_list = [
        AgencyBanner.display_order,
        AgencyBanner.title,
        AgencyBanner.tag,
        AgencyBanner.is_active,
        AgencyBanner.updated_at,
    ]
    column_labels = {
        AgencyBanner.display_order: "Order",
        AgencyBanner.title: "Headline",
        AgencyBanner.tag: "Tag",
        AgencyBanner.is_active: "Active",
        AgencyBanner.updated_at: "Updated At",
    }
    column_sortable_list = [AgencyBanner.display_order, AgencyBanner.is_active]
    column_default_sort = ("display_order", False)
    form_columns = [
        AgencyBanner.title,
        AgencyBanner.subtitle,
        AgencyBanner.tag,
        AgencyBanner.link_url,
        AgencyBanner.button_text,
        AgencyBanner.is_active,
        AgencyBanner.display_order,
    ]

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in ("super_admin", "broker_agent")


# ==========================================
# 3. System & Security Category
# ==========================================


class SystemConfigAdmin(ModelView, model=SystemConfig):
    name = "System Configuration"
    name_plural = "System Configuration"
    category = "System & Security"
    icon = "fa-solid fa-gears"

    can_create = True
    can_delete = False

    column_list = [
        SystemConfig.business_scope_mode,
        SystemConfig.operator_legal_name,
        SystemConfig.partner_name,
        SystemConfig.relationship_status,
        SystemConfig.site_title,
        SystemConfig.storage_provider,
        SystemConfig.updated_at,
    ]
    column_labels = {
        SystemConfig.business_scope_mode: "Regulatory Scope Mode",
        SystemConfig.operator_legal_name: "Operator Legal Name",
        SystemConfig.partner_name: "Broker Partner",
        SystemConfig.relationship_status: "Partnership Status",
        SystemConfig.site_title: "Website Title",
        SystemConfig.storage_provider: "Storage Provider",
        SystemConfig.updated_at: "Last Saved",
    }
    form_columns = [
        # 1. Regulatory Scope Gate & Intermediary Alignment
        SystemConfig.business_scope_mode,
        SystemConfig.operator_legal_name,
        SystemConfig.operator_ico,
        SystemConfig.operator_role,
        SystemConfig.operator_website_url,
        SystemConfig.partner_name,
        SystemConfig.partner_ico,
        SystemConfig.partner_role,
        SystemConfig.partner_cnb_id,
        SystemConfig.partner_website_url,
        SystemConfig.relationship_status,
        SystemConfig.relationship_valid_from,
        SystemConfig.relationship_valid_until,
        SystemConfig.public_wording_approved,
        SystemConfig.dpa_status,
        SystemConfig.dpa_valid_from,
        SystemConfig.dpa_valid_until,
        SystemConfig.lead_only_fallback_url,
        # 2. Portal Branding & Disclosure
        SystemConfig.site_title,
        SystemConfig.site_description,
        SystemConfig.site_icon_url,
        SystemConfig.support_email,
        SystemConfig.broker_legal_disclosure,
        # 3. Storage Settings
        SystemConfig.storage_provider,
        SystemConfig.s3_endpoint,
        SystemConfig.s3_bucket,
        SystemConfig.s3_region,
        SystemConfig.s3_access_key,
        SystemConfig.s3_secret_key,
        # 4. Live Chat
        SystemConfig.crisp_website_id,
        SystemConfig.crisp_custom_color,
        SystemConfig.crisp_position,
        # 5. Domain & Ingress
        SystemConfig.production_ingress_name,
        SystemConfig.primary_domain,
        SystemConfig.secondary_domain,
        # 6. JSON Configs
        SystemConfig.form_profile_config,
        SystemConfig.features_config,
        # 7. Document Intake Policy (Decoupled from Broker Scope)
        SystemConfig.document_intake_policy,
        SystemConfig.passport_required,
        SystemConfig.study_proof_required,
        SystemConfig.accepted_study_proof_types,
        SystemConfig.document_collection_approved,
        SystemConfig.document_collection_evidence_id,
        SystemConfig.document_collection_approved_at,
        # 8. Anti-Abuse & Contact Verification Gate
        SystemConfig.anti_abuse_mode,
        SystemConfig.turnstile_enabled,
        SystemConfig.turnstile_site_key,
        SystemConfig.turnstile_secret_key,
        SystemConfig.contact_verification_mode,
    ]
    form_overrides = dict(
        business_scope_mode=SelectField,
        operator_role=SelectField,
        partner_role=SelectField,
        relationship_status=SelectField,
        dpa_status=SelectField,
        storage_provider=SelectField,
        crisp_custom_color=SelectField,
        crisp_position=SelectField,
        production_ingress_name=SelectField,
        document_intake_policy=SelectField,
        anti_abuse_mode=SelectField,
        contact_verification_mode=SelectField,
    )
    form_args = dict(
        document_intake_policy=dict(
            choices=[
                ("DISABLED", "DISABLED (Default: No sensitive document collection)"),
                (
                    "VERIFIED_LEAD",
                    "VERIFIED_LEAD (Collect documents after contact verification)",
                ),
                (
                    "INITIAL_REQUIRED",
                    "INITIAL_REQUIRED (Passport photo page and study proof required before final submission)",
                ),
            ],
            label="Document Intake Policy",
            description="Decoupled from distribution mode. Requires written evidence ID before switching to INITIAL_REQUIRED.",
        ),
        anti_abuse_mode=dict(
            choices=[
                ("NORMAL", "NORMAL (Honeypot, IP rate-limiting, duplicate prevention)"),
                (
                    "STRICT",
                    "STRICT (Enforces Turnstile captcha and stricter IP limits)",
                ),
            ],
            label="Anti-Abuse Mode",
        ),
        contact_verification_mode=dict(
            choices=[
                ("NONE", "NONE (Direct intake without OTP)"),
                ("EMAIL_OTP", "EMAIL_OTP (Sends 6-digit verification code to email)"),
                (
                    "STRICT",
                    "STRICT (Mandatory email verification before upload/submission)",
                ),
            ],
            label="Contact Verification Mode",
        ),
        business_scope_mode=dict(
            choices=[
                (
                    "LEAD_ONLY",
                    "LEAD_ONLY (Safest Default: Neutral info & lead inquiry intake only, no passport uploads)",
                ),
                (
                    "ASSISTED_APPLICATION",
                    "ASSISTED_APPLICATION (Full digital passport upload & dossier ingestion under verified broker DPA)",
                ),
                (
                    "REGULATED_DISTRIBUTION",
                    "REGULATED_DISTRIBUTION (Disabled in source-available distribution)",
                ),
            ],
            label="Regulatory Scope & Feature Gate",
            description="Controls public functionality according to legal authorizations. Default LEAD_ONLY collects basic inquiries. ASSISTED_APPLICATION requires: active cooperation agreement + active DPA + approved workflow scope + verified product version + verified form recipe.",
        ),
        operator_role=dict(
            choices=[
                (
                    "tipar",
                    "Tipař (Lead introducer / referral entity per Act No. 170/2018 Coll.)",
                ),
                ("technology_provider", "Technology & IT Workflow Provider"),
                ("broker", "Licensed Broker (Requires ČNB registry filing)"),
            ],
            label="Operator Contractual Role",
            description="Role defined in the commercial cooperation agreement.",
        ),
        operator_website_url=dict(
            label="Operator Official Website URL",
            description="Official homepage URL for HKTSE s.r.o. (e.g. https://hktse.eu.org).",
        ),
        partner_role=dict(
            choices=[
                ("makler", "Makléř (Licensed Independent Insurance Broker)"),
                ("agent", "Samostatný zprostředkovatel / Agent"),
                ("underwriter", "Direct Insurance Carrier / Underwriter"),
            ],
            label="Partner Contractual Role",
            description="Contractual role of the supervising intermediary.",
        ),
        partner_website_url=dict(
            label="Partner Official Website URL",
            description="Official homepage URL for České pojištění a.s. (e.g. https://ceskepojisteni.cz).",
        ),
        relationship_status=dict(
            choices=[
                ("VERIFIED", "VERIFIED (Active valid agreement signed on 2026-03-02)"),
                ("PENDING_CONFIRMATION", "PENDING_CONFIRMATION (Under review)"),
                ("HISTORICAL", "HISTORICAL (Expired or superseded contract)"),
                ("DISABLED", "DISABLED (Temporarily suspended)"),
            ],
            label="Partnership Agreement Status",
        ),
        dpa_status=dict(
            choices=[
                (
                    "VERIFIED",
                    "VERIFIED (Bilateral DPA signed on 2026-03-02, České pojištění as controller)",
                ),
                ("PENDING", "PENDING (Draft DPA pending signatures)"),
                ("EXPIRED", "EXPIRED (DPA expired or terminated)"),
            ],
            label="GDPR Data Processing Agreement (DPA) Status",
        ),
        features_config=dict(
            label="Home Feature Cards Config (JSON)",
            description="JSON array defining feature cards on the public homepage. Leave empty to use default professional security features.",
        ),
        storage_provider=dict(
            choices=[
                ("local", "Local Disk Storage (/app/uploads)"),
                ("s3", "S3 / Object Storage (AWS S3, Cloudflare R2, MinIO)"),
            ],
            label="Storage Provider",
            description="Choose where uploaded customer passport scans and insurance documents are stored.",
        ),
        crisp_custom_color=dict(
            choices=[
                ("blue", "Classic Blue (Default)"),
                ("azure", "Azure Cyan"),
                ("green", "Emerald Green"),
                ("orange", "Amber Orange"),
                ("red", "Crimson Red"),
                ("purple", "Indigo Purple"),
                ("grey", "Slate Grey"),
                ("black", "Dark Carbon"),
            ],
            label="Crisp Live Chat Widget Color Theme",
            description="Color scheme of the floating Crisp chat widget on your public portal.",
        ),
        crisp_position=dict(
            choices=[
                ("right", "Bottom Right (Standard Default)"),
                ("left", "Bottom Left"),
            ],
            label="Crisp Live Chat Widget Screen Position",
            description="Choose whether the floating Crisp customer support chat bubble appears in the bottom right or bottom left corner of all portal pages.",
        ),
        crisp_website_id=dict(
            label="Crisp Live Chat Website ID (Key)",
            description="Enter your Crisp Website ID (36-char UUID, e.g. 168677e2-0aa6-45ec-a486-83855b18c6f4). Found in Crisp Dashboard > Settings > Website Settings.",
        ),
        site_title=dict(
            label="Website Title",
            description="Brand title shown in the customer's browser tab and portal header.",
        ),
        site_description=dict(
            label="SEO Meta Description",
            description="Description shown in Google search results and social share previews.",
        ),
        site_icon_url=dict(
            label="Brand Icon / Favicon URL",
            description="Relative path (e.g. /favicon.svg) or full CDN URL to your logo/favicon.",
        ),
        support_email=dict(
            label="Official Support Email",
            description="Email shown on customer support pages and email receipts (e.g. insurance@hktse.eu.org).",
        ),
        broker_legal_disclosure=dict(
            label="Broker Legal & Regulatory Disclosure",
            description="Official regulatory disclosure displayed in website footer (Accurate intermediary status under Czech law).",
        ),
        production_ingress_name=dict(
            choices=[
                ("Cloudflare Tunnel", "Cloudflare Tunnel (Default / Zero Trust)"),
                ("Nginx Reverse Proxy", "Nginx Reverse Proxy"),
                ("Caddy Reverse Proxy", "Caddy Web Server / Reverse Proxy"),
                ("Traefik Ingress", "Traefik Cloud Native Ingress"),
                ("Direct Port Binding", "Direct Port Binding / IP"),
            ],
            label="Production Ingress Architecture",
            description="Preset selection for your production network ingress (No manual typing required).",
        ),
        primary_domain=dict(
            label="Primary Production Domain",
            description="Main domain where this portal is accessed by clients (e.g. insure.hktse.eu.org).",
        ),
        secondary_domain=dict(
            label="Secondary / Regional Domain",
            description="Alternate or regional domain (e.g. pojisteni.hktse.eu.org).",
        ),
        form_profile_config=dict(
            label="Configurable Application Form Recipe (JSON Profile)",
            description="Configures required/optional underwriting fields collected on the frontend form.",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] == "super_admin"

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] == "super_admin"

    async def on_model_change(self, data, model, is_created, request):
        if is_created:
            with self.session_maker() as session:
                existing = session.query(SystemConfig).first()
                if existing:
                    raise Exception(
                        "System Configuration already exists. Please edit the existing entry."
                    )
        # Automatically clean and extract 36-character UUID from Crisp script or string
        if "crisp_website_id" in data and data["crisp_website_id"]:
            val = str(data["crisp_website_id"]).strip()
            uuid_match = re.search(
                r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})",
                val,
            )
            if uuid_match:
                data["crisp_website_id"] = uuid_match.group(1).lower()
        return await super().on_model_change(data, model, is_created, request)


class AdminUserAdmin(ModelView, model=AdminUser):
    name = "Admin User"
    name_plural = "Admin Users"
    category = "System & Security"
    icon = "fa-solid fa-users-gear"

    column_list = [
        AdminUser.username,
        AdminUser.display_name,
        AdminUser.role,
        AdminUser.company,
        AdminUser.is_active,
        AdminUser.last_login_at,
    ]
    column_labels = {
        AdminUser.username: "Username",
        AdminUser.display_name: "Display Name / Title",
        AdminUser.role: "Assigned Role",
        AdminUser.company: "Assigned Insurance Co.",
        AdminUser.is_active: "Active",
        AdminUser.last_login_at: "Last Login",
    }
    form_columns = [
        AdminUser.username,
        AdminUser.display_name,
        AdminUser.email,
        AdminUser.role,
        AdminUser.company,
        AdminUser.is_active,
        AdminUser.password_hash,
    ]
    form_overrides = dict(
        password_hash=PasswordField,
        role=SelectField,
    )
    form_args = dict(
        role=dict(
            choices=[
                ("super_admin", "Super Administrator (Full System & User Control)"),
                (
                    "broker_agent",
                    "Broker Agent / Underwriter (All Applications & Plans)",
                ),
                (
                    "company_partner",
                    "Insurance Company Partner (Designated Company Only)",
                ),
                (
                    "compliance_auditor",
                    "Compliance Auditor (Read-Only Audit & Applications)",
                ),
            ],
            label="Assigned Role",
            description="Predefined role determining system privileges and data isolation.",
        ),
        company=dict(
            label="Assigned Insurance Company",
            description="Required if role is 'Insurance Company Partner'. Limits user to this company's applications and plans.",
        ),
        password_hash=dict(label="Password (Leave empty to keep current password)"),
        display_name=dict(
            label="Display Name / Contact Name",
            description="e.g. Viktoriia Chuvakova (PVZP Underwriting)",
        ),
        email=dict(label="Contact Email"),
        is_active=dict(
            label="Account Active",
            description="Uncheck to immediately suspend access without deleting history.",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] == "super_admin"

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] == "super_admin"

    async def on_model_change(self, data, model, is_created, request):
        role = data.get("role")
        company = data.get("company")
        if role == "company_partner" and not company:
            raise Exception(
                "An Insurance Company Partner account MUST be assigned to an Insurance Company."
            )

        password = data.get("password_hash")
        if is_created:
            if not password:
                raise Exception(
                    "Password is required for newly created administrators."
                )
            data["password_hash"] = pwd_context.hash(password)
        else:
            if password:
                data["password_hash"] = pwd_context.hash(password)
            else:
                if "password_hash" in data:
                    del data["password_hash"]
        return await super().on_model_change(data, model, is_created, request)


class AuditLogAdmin(ModelView, model=AuditLog):
    name = "Audit Log"
    name_plural = "Audit Logs"
    category = "System & Security"
    icon = "fa-solid fa-shield-halved"

    column_list = [
        AuditLog.sequence,
        AuditLog.action,
        AuditLog.user_ip,
        AuditLog.entry_hash,
        AuditLog.created_at,
    ]
    column_labels = {
        AuditLog.sequence: "Seq #",
        AuditLog.action: "Audit Action",
        AuditLog.user_ip: "Client IP",
        AuditLog.entry_hash: "Tamper-Evident SHA-256",
        AuditLog.created_at: "Timestamp",
    }
    can_create = False
    can_edit = False
    can_delete = False
    column_sortable_list = [AuditLog.created_at, AuditLog.sequence, AuditLog.action]
    column_default_sort = ("created_at", True)

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )


# ==========================================
# 4. Regulatory & Compliance Category
# ==========================================


class EvidenceRecordAdmin(ModelView, model=EvidenceRecord):
    name = "Contract & Evidence Record"
    name_plural = "Contract & Evidence Records"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-file-contract"

    column_list = [
        EvidenceRecord.title,
        EvidenceRecord.evidence_type,
        EvidenceRecord.source_entity,
        EvidenceRecord.verification_status,
        EvidenceRecord.valid_from,
        EvidenceRecord.sha256,
    ]
    column_labels = {
        EvidenceRecord.title: "Document Title",
        EvidenceRecord.evidence_type: "Evidence Type",
        EvidenceRecord.source_entity: "Source Entity",
        EvidenceRecord.verification_status: "Verification Status",
        EvidenceRecord.valid_from: "Valid From",
        EvidenceRecord.sha256: "SHA-256 Digest",
    }
    form_overrides = dict(
        evidence_type=SelectField,
        verification_status=SelectField,
    )
    form_args = dict(
        evidence_type=dict(
            choices=[
                ("contract", "Cooperation Agreement (Smlouva o spolupráci)"),
                ("dpa", "GDPR Data Processing Agreement (DPA)"),
                ("price_list", "Official Price Book (Ceník pojištění)"),
                ("license_filing", "Regulatory Authority / ČNB Filing"),
            ],
            label="Evidence Document Type",
        ),
        verification_status=dict(
            choices=[
                ("VERIFIED", "VERIFIED (Current active authorized document)"),
                (
                    "PENDING_CONFIRMATION",
                    "PENDING_CONFIRMATION (Pending counter-signing)",
                ),
                ("HISTORICAL", "HISTORICAL (Superceded or archived document)"),
                ("EXPIRED", "EXPIRED (Past expiration date)"),
                ("DISABLED", "DISABLED (Suspended)"),
            ],
            label="Verification Status",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )


class ProductVersionAdmin(ModelView, model=ProductVersion):
    name = "Product Version"
    name_plural = "Product Versions"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-code-branch"

    column_list = [
        ProductVersion.product_code,
        ProductVersion.product_name,
        ProductVersion.version,
        ProductVersion.status,
        ProductVersion.valid_from,
        ProductVersion.valid_until,
    ]
    form_overrides = dict(
        status=SelectField,
    )
    form_args = dict(
        status=dict(
            choices=[
                ("VERIFIED", "VERIFIED (Actively quotable in portal)"),
                (
                    "HISTORICAL",
                    "HISTORICAL (Reference only; strictly forbidden from public quotation)",
                ),
                (
                    "PENDING_CONFIRMATION",
                    "PENDING_CONFIRMATION (Draft version under review)",
                ),
                ("EXPIRED", "EXPIRED (Validity window ended)"),
                ("DISABLED", "DISABLED (Deactivated)"),
            ],
            label="Product Quotation Status",
        )
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )


class PriceBookAdmin(ModelView, model=PriceBook):
    name = "Price Book"
    name_plural = "Price Books"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-book-bookmark"

    column_list = [
        PriceBook.book_code,
        PriceBook.version,
        PriceBook.effective_from,
        PriceBook.effective_until,
        PriceBook.status,
    ]
    form_overrides = dict(
        status=SelectField,
    )
    form_args = dict(
        status=dict(
            choices=[
                ("VERIFIED", "VERIFIED (Active pricing)"),
                ("HISTORICAL", "HISTORICAL (Non-quotable archive)"),
                ("PENDING_CONFIRMATION", "PENDING_CONFIRMATION"),
                ("EXPIRED", "EXPIRED"),
            ],
            label="Price Book Status",
        )
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )


class PriceRateAdmin(ModelView, model=PriceRate):
    name = "Price Rate"
    name_plural = "Price Rates"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-tag"

    column_list = [
        PriceRate.plan_variant,
        PriceRate.duration_months,
        PriceRate.target_group,
        PriceRate.amount_czk,
    ]

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "broker_agent",
            "compliance_auditor",
        )


class FormRecipeAdmin(ModelView, model=FormRecipe):
    name = "Form Recipe"
    name_plural = "Form Recipes"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-cubes-stacked"

    column_list = [
        FormRecipe.version,
        FormRecipe.status,
        FormRecipe.created_at,
    ]

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )


class LegalDocumentVersionAdmin(ModelView, model=LegalDocumentVersion):
    name = "Legal Policy Version"
    name_plural = "Legal Policy Versions"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-scale-balanced"

    column_list = [
        LegalDocumentVersion.doc_type,
        LegalDocumentVersion.version,
        LegalDocumentVersion.title,
        LegalDocumentVersion.status,
        LegalDocumentVersion.content_sha256,
        LegalDocumentVersion.effective_from,
    ]
    form_overrides = dict(
        doc_type=SelectField,
        status=SelectField,
    )
    form_args = dict(
        doc_type=dict(
            choices=[
                ("terms", "Terms of Service"),
                ("privacy", "Privacy Policy & GDPR Processing Notice"),
                ("intermediary_disclosure", "Intermediary Tipař / Makléř Disclosure"),
            ],
            label="Document Classification",
        ),
        status=dict(
            choices=[
                ("ACTIVE", "ACTIVE (Currently enforced)"),
                ("DRAFT", "DRAFT (Under review)"),
                ("SUPERSEDED", "SUPERSEDED (Replaced by newer version)"),
            ],
            label="Policy Status",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )


class PartnerHandoffConsentAdmin(ModelView, model=PartnerHandoffConsent):
    name = "Broker Handoff Consent"
    name_plural = "Broker Handoff Consents"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-handshake-simple"

    column_list = [
        PartnerHandoffConsent.application_id,
        PartnerHandoffConsent.recipient,
        PartnerHandoffConsent.recipient_role,
        PartnerHandoffConsent.ip_address,
        PartnerHandoffConsent.consented_at,
    ]
    can_create = False
    can_edit = False
    can_delete = False

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )


class PrivacyRequestAdmin(ModelView, model=PrivacyRequest):
    name = "GDPR Rights Request"
    name_plural = "GDPR Rights Requests"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-user-shield"

    column_list = [
        PrivacyRequest.request_type,
        PrivacyRequest.email,
        PrivacyRequest.status,
        PrivacyRequest.received_at,
        PrivacyRequest.completed_at,
    ]
    form_overrides = dict(
        request_type=SelectField,
        status=SelectField,
    )
    form_args = dict(
        request_type=dict(
            choices=[
                ("access", "Article 15: Right of Access"),
                ("rectification", "Article 16: Right to Rectification"),
                ("erasure", "Article 17: Right to Erasure ('To Be Forgotten')"),
                ("restriction", "Article 18: Right to Restriction of Processing"),
                ("portability", "Article 20: Right to Data Portability"),
            ],
            label="GDPR Request Type",
        ),
        status=dict(
            choices=[
                ("RECEIVED", "RECEIVED (Open intake)"),
                ("IN_PROGRESS", "IN_PROGRESS (Under investigation)"),
                ("COMPLETED", "COMPLETED (Resolved & notified)"),
                ("REJECTED", "REJECTED (Lawful retention exemption applies)"),
            ],
            label="Resolution Status",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )


class SecurityIncidentAdmin(ModelView, model=SecurityIncident):
    name = "Security Incident Register"
    name_plural = "Security Incident Register"
    category = "Regulatory & Compliance"
    icon = "fa-solid fa-triangle-exclamation"

    column_list = [
        SecurityIncident.incident_title,
        SecurityIncident.severity,
        SecurityIncident.status,
        SecurityIncident.detected_at,
        SecurityIncident.controller_notification_deadline,
    ]
    form_overrides = dict(
        severity=SelectField,
        status=SelectField,
    )
    form_args = dict(
        severity=dict(
            choices=[
                ("LOW", "LOW (Minor anomaly, no breach)"),
                ("MEDIUM", "MEDIUM (Restricted impact)"),
                ("HIGH", "HIGH (Potential data disclosure, urgent audit)"),
                (
                    "CRITICAL",
                    "CRITICAL (Immediate DPO & supervisory reporting required)",
                ),
            ],
            label="Severity Level",
        ),
        status=dict(
            choices=[
                ("DETECTED", "DETECTED"),
                ("CONTAINED", "CONTAINED"),
                ("RESOLVED", "RESOLVED"),
                ("FALSE_POSITIVE", "FALSE_POSITIVE"),
            ],
            label="Incident Status",
        ),
    )

    def is_accessible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )

    def is_visible(self, request: Request) -> bool:
        return get_current_admin(request)["role"] in (
            "super_admin",
            "compliance_auditor",
        )
