import csv
import io
from uuid import UUID

from app.models.enums import LeadStatus
from app.repositories.lead_activity_repository import LeadActivityRepository
from app.repositories.lead_repository import LeadRepository
from app.schemas.lead import LeadCreate, LeadFilter
from app.services.audit_log_service import AuditLogService


class LeadImportExportService:
    REQUIRED_COLUMNS = {"first_name"}
    OPTIONAL_COLUMNS = {
        "last_name",
        "email",
        "phone",
        "company",
        "job_title",
        "source",
        "notes",
        "assigned_to",
    }

    @classmethod
    def import_csv(cls, db, current_user, content: bytes):
        if current_user.role.name not in ["Admin", "Manager"]:
            raise ValueError("You do not have permission to import leads.")

        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        headers = set(reader.fieldnames or [])
        missing = cls.REQUIRED_COLUMNS - headers
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

        allowed = cls.REQUIRED_COLUMNS | cls.OPTIONAL_COLUMNS
        errors = []
        imported = 0
        for row_number, row in enumerate(reader, start=2):
            extra_data = {key: value for key, value in row.items() if key in allowed}
            if not extra_data.get("first_name"):
                errors.append({"row": row_number, "error": "first_name is required"})
                continue
            if extra_data.get("assigned_to"):
                try:
                    extra_data["assigned_to"] = UUID(extra_data["assigned_to"])
                except ValueError:
                    errors.append({"row": row_number, "error": "assigned_to must be a UUID"})
                    continue
            lead = LeadRepository.create(
                db=db,
                lead_data=LeadCreate(**extra_data),
                organization_id=current_user.organization_id,
            )
            LeadActivityRepository.create(
                db=db,
                lead_id=lead.id,
                user_id=current_user.id,
                activity_type="LEAD_IMPORTED",
                description="Lead imported from CSV.",
            )
            imported += 1

        AuditLogService.record(
            db=db,
            current_user=current_user,
            action="CSV_IMPORT",
            entity_type="Lead",
            description=f"Imported {imported} leads from CSV.",
            metadata_json={"errors": errors},
        )
        return {"imported": imported, "errors": errors}

    @staticmethod
    def export_csv(db, current_user, filters: LeadFilter) -> str:
        filters.page = 1
        filters.page_size = 100
        rows = LeadRepository.list(
            db=db,
            organization_id=current_user.organization_id,
            filters=filters,
            current_user=current_user,
        )["items"]
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "company",
            "job_title",
            "source",
            "status",
            "lead_score",
        ])
        for lead in rows:
            writer.writerow([
                lead.id,
                lead.first_name,
                lead.last_name,
                lead.email,
                lead.phone,
                lead.company,
                lead.job_title,
                lead.source,
                lead.status.value if isinstance(lead.status, LeadStatus) else lead.status,
                lead.lead_score,
            ])
        return output.getvalue()
