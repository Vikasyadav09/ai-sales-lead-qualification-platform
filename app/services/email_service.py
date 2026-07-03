from app.repositories.email_repository import EmailRepository
from app.repositories.lead_activity_repository import LeadActivityRepository
from app.repositories.lead_repository import LeadRepository
from app.services.audit_log_service import AuditLogService


class EmailService:
    @staticmethod
    def send_lead_email(db, current_user, lead_id, payload):
        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )
        if not lead:
            raise ValueError("Lead not found.")
        to_email = payload.to_email or lead.email
        if not to_email:
            raise ValueError("Lead does not have an email address.")

        email = EmailRepository.create(
            db=db,
            organization_id=current_user.organization_id,
            lead_id=lead.id,
            sent_by=current_user.id,
            to_email=to_email,
            subject=payload.subject,
            body=payload.body,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=current_user.id,
            activity_type="EMAIL_SENT",
            description=f"Email sent to {to_email}.",
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="EMAIL_SENT",
            entity_type="Lead",
            entity_id=lead.id,
            description=f"Email sent to {to_email}.",
        )
        return email

    @staticmethod
    def history(db, current_user, lead_id):
        return EmailRepository.list_by_lead(
            db=db,
            organization_id=current_user.organization_id,
            lead_id=lead_id,
        )
