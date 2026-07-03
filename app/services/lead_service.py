from uuid import UUID

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.lead_repository import LeadRepository
from app.schemas.lead import (
    LeadCreate,
    LeadFilter,
    LeadUpdate,
)
from app.services.ai_scoring_service import (
    AILeadScoringService,
)
from app.tasks.ai_tasks import lead_scoring_task
from app.repositories.lead_note_repository import (
    LeadNoteRepository,
)
from app.repositories.lead_activity_repository import (
    LeadActivityRepository,
)
from app.services.audit_log_service import AuditLogService

class LeadService:

    @staticmethod
    def create_lead(
        db,
        current_user,
        lead_data,
    ):

        if current_user.role.name not in [
            "Admin",
            "Manager",
        ]:
            raise ValueError(
                "You do not have permission to create leads."
            )

        if lead_data.assigned_to:

            assigned_user = UserRepository.get_active_user_by_id(
                db=db,
                user_id=lead_data.assigned_to,
                organization_id=current_user.organization_id,
            )

            if not assigned_user:
                raise ValueError(
                    "Assigned user not found in your organization."
                )

        lead = LeadRepository.create(
            db=db,
            lead_data=lead_data,
            organization_id=current_user.organization_id,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=current_user.id,
            activity_type="LEAD_CREATED",
            description="Lead created.",
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="CREATE_LEAD",
            entity_type="Lead",
            entity_id=lead.id,
            description="Lead created.",
        )

        lead_scoring_task.delay(
            str(lead.id)
        )

        return lead

        

    @staticmethod
    def get_lead(
        db,
        current_user: User,
        lead_id: UUID,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")
        if (
            current_user.role.name == "Sales Rep"
            and lead.assigned_to != current_user.id
      ):
            raise ValueError(
                "You do not have permission to access this lead."
        )    
         

        return lead

    @staticmethod
    def list_leads(
        db,
        current_user: User,
        filters: LeadFilter,
    ):
        return LeadRepository.list(
            db=db,
            organization_id=current_user.organization_id,
            filters=filters,
            current_user=current_user,
        )

    @staticmethod
    def update_lead(
        db,
        current_user: User,
        lead_id: UUID,
        lead_data: LeadUpdate,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")
        if (
            current_user.role.name == "Sales Rep"
            and lead.assigned_to != current_user.id
       ):
            raise ValueError(
                "You do not have permission to update this lead."
        )    

        if current_user.role.name not in [
            "Admin",
            "Manager",
            "Sales Rep",
        ]:
            raise ValueError(
                "You do not have permission to update leads."
            )
        if lead_data.assigned_to:

            assigned_user = UserRepository.get_active_user_by_id(
                db=db,
                user_id=lead_data.assigned_to,
                organization_id=current_user.organization_id,
            )

            if not assigned_user:
                raise ValueError(
                    "Assigned user not found in your organization."
                )    

        old_status = lead.status

        updated_lead = LeadRepository.update(
            db=db,
            lead=lead,
            lead_data=lead_data,
        )
        if lead_data.assigned_to:
            assigned_user = UserRepository.get_active_user_by_id(
                db=db,
                user_id=lead_data.assigned_to,
                organization_id=current_user.organization_id,
            )

            LeadActivityRepository.create(
                db=db,
                lead_id=updated_lead.id,
                user_id=current_user.id,
                activity_type="LEAD_ASSIGNED",
                description=f"Lead assigned to {assigned_user.full_name}",
            )

        if (
            lead_data.status
            and old_status != updated_lead.status
        ):
            LeadActivityRepository.create(
                db=db,
                lead_id=updated_lead.id,
                user_id=current_user.id,
                activity_type="STATUS_CHANGED",
                description=f"Status changed to {updated_lead.status.value}",
            )
            AuditLogService.record(
                db=db,
                current_user=current_user,
                action="STATUS_CHANGED",
                entity_type="Lead",
                entity_id=updated_lead.id,
                description=f"Status changed to {updated_lead.status.value}",
            )

        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="UPDATE_LEAD",
            entity_type="Lead",
            entity_id=updated_lead.id,
            description="Lead updated.",
        )

        return updated_lead

    @staticmethod
    def delete_lead(
        db,
        current_user: User,
        lead_id: UUID,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")

        if current_user.role.name != "Admin":
            raise ValueError(
                "Only Admin can delete leads."
            )

        LeadRepository.soft_delete(
            db=db,
            lead=lead,
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="DELETE_LEAD",
            entity_type="Lead",
            entity_id=lead.id,
            description="Lead deleted.",
        )

        return {
            "message": "Lead deleted successfully."
        }
    @staticmethod
    def rescore_lead(
        db,
        current_user: User,
        lead_id: UUID,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        if (
            current_user.role.name == "Sales Rep"
            and lead.assigned_to != current_user.id
        ):
            raise ValueError(
                "You do not have permission to rescore this lead."
            )

        ai_result = AILeadScoringService.score_lead(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )

        lead.lead_score = ai_result.lead_score
        lead.ai_category = ai_result.category
        lead.ai_reason = ai_result.reason

        return LeadRepository.save(
            db=db,
            lead=lead,
        )   
    @staticmethod
    def generate_lead_summary(
        db,
        current_user: User,
        lead_id: UUID,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        summary = AILeadScoringService.generate_summary(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )

        return {
            "summary": summary
        }     
    @staticmethod
    def generate_email_draft(
        db,
        current_user,
        lead_id,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        return AILeadScoringService.generate_email_draft(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )  
    @staticmethod
    def generate_intelligence_report(
        db,
        current_user,
        lead_id,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        return AILeadScoringService.generate_intelligence_report(
            company=lead.company,
            job_title=lead.job_title,
            source=lead.source,
            notes=lead.notes,
        )   
    @staticmethod
    def update_lead_status(
        db,
        current_user: User,
        lead_id: UUID,
        status: LeadStatus,
    ):

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        if (
            current_user.role.name == "Sales Rep"
            and lead.assigned_to != current_user.id
        ):
            raise ValueError(
                "You do not have permission to update this lead."
            )

        if current_user.role.name not in [
            "Admin",
            "Manager",
            "Sales Rep",
        ]:
            raise ValueError(
                "You do not have permission."
            )

        updated_lead = LeadRepository.update_status(
            db=db,
            lead=lead,
            status=status,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=updated_lead.id,
            user_id=current_user.id,
            activity_type="STATUS_CHANGED",
            description=f"Status changed to {updated_lead.status.value}",
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="STATUS_CHANGED",
            entity_type="Lead",
            entity_id=updated_lead.id,
            description=f"Status changed to {updated_lead.status.value}",
        )
        return updated_lead       
    @staticmethod
    def assign_lead(
        db,
        current_user: User,
        lead_id: UUID,
        assigned_to: UUID,
    ):
        if current_user.role.name not in [
            "Admin",
            "Manager",
        ]:
            raise ValueError(
                "Only Admin or Manager can assign leads."
            )

        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError(
                "Lead not found."
            )

        user = UserRepository.get_active_user_by_id(
            db=db,
            user_id=assigned_to,
            organization_id=current_user.organization_id,
        )

        if not user:
            raise ValueError(
                "User not found."
            )

        updated_lead = LeadRepository.assign_lead(
            db=db,
            lead=lead,
            user_id=assigned_to,
        )
        LeadActivityRepository.create(
            db=db,
            lead_id=updated_lead.id,
            user_id=current_user.id,
            activity_type="LEAD_ASSIGNED",
            description=f"Lead assigned to {user.full_name}",
        )
        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="LEAD_ASSIGNED",
            entity_type="Lead",
            entity_id=updated_lead.id,
            description=f"Lead assigned to {user.full_name}",
        )
        return updated_lead    
    @staticmethod
    def add_note(
        db,
        current_user,
        lead_id,
        note_data,
    ):
        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")

        return LeadNoteRepository.create(
            db=db,
            lead_id=lead.id,
            user_id=current_user.id,
            note=note_data.note,
        )   
    @staticmethod
    def get_notes(
        db,
        current_user,
        lead_id,
    ):
        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")

        return LeadNoteRepository.list_by_lead(
            db=db,
            lead_id=lead.id,
        )     
    @staticmethod
    def get_lead_timeline(
        db,
        current_user,
        lead_id,
    ):
        lead = LeadRepository.get_by_id(
            db=db,
            lead_id=lead_id,
            organization_id=current_user.organization_id,
        )

        if not lead:
            raise ValueError("Lead not found.")

        return LeadActivityRepository.get_by_lead(
            db=db,
            lead_id=lead_id,
        )    
