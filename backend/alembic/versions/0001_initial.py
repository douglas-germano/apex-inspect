from __future__ import annotations

"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-25 00:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    user_role = sa.Enum("admin", "engenheiro", "tecnico", "cliente", name="userrole")
    equipment_type = sa.Enum("munck", "ponte_rolante", "empilhadeira", "compressor", "vaso_pressao", "caldeira", "maquina_nr12", "spda", "outro", name="equipmenttype")
    equipment_status = sa.Enum("regular", "vencendo", "vencido", "interditado", name="equipmentstatus")
    inspection_conclusion = sa.Enum("aprovado", "aprovado_com_restricoes", "reprovado", name="inspectionconclusion")
    inspection_status = sa.Enum("rascunho", "em_revisao", "finalizado", "cancelado", name="inspectionstatus")
    answer_status = sa.Enum("conforme", "nao_conforme", "nao_aplicavel", name="checklistanswerstatus")
    report_status = sa.Enum("rascunho", "emitido", "cancelado", name="reportstatus")

    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("legal_name", sa.String(255), nullable=False),
        sa.Column("trade_name", sa.String(255)),
        sa.Column("cnpj", sa.String(32)),
        sa.Column("address", sa.String(255)),
        sa.Column("city", sa.String(120)),
        sa.Column("state", sa.String(2)),
        sa.Column("phone", sa.String(40)),
        sa.Column("email", sa.String(255)),
        sa.Column("responsible", sa.String(255)),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_companies_cnpj", "companies", ["cnpj"], unique=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "equipment",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("type", equipment_type, nullable=False),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("manufacturer", sa.String(120)),
        sa.Column("model", sa.String(120)),
        sa.Column("serial_number", sa.String(120)),
        sa.Column("asset_tag", sa.String(120)),
        sa.Column("location", sa.String(180)),
        sa.Column("capacity", sa.String(120)),
        sa.Column("manufacture_year", sa.Integer()),
        sa.Column("applicable_standard", sa.String(80)),
        sa.Column("inspection_periodicity_months", sa.Integer(), default=12),
        sa.Column("last_inspection_date", sa.Date()),
        sa.Column("next_inspection_date", sa.Date()),
        sa.Column("status", equipment_status, default="regular"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_equipment_company_id", "equipment", ["company_id"])
    op.create_index("ix_equipment_status", "equipment", ["status"])

    op.create_table(
        "checklist_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(180), nullable=False, unique=True),
        sa.Column("equipment_type", equipment_type),
        sa.Column("standard", sa.String(80)),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "checklist_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("checklist_templates.id"), nullable=False),
        sa.Column("position", sa.Integer(), default=0),
        sa.Column("section", sa.String(120)),
        sa.Column("requirement", sa.Text(), nullable=False),
        sa.Column("reference", sa.String(120)),
        sa.Column("is_required", sa.Boolean(), default=True),
    )
    op.create_index("ix_checklist_items_template_id", "checklist_items", ["template_id"])

    op.create_table(
        "inspections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("equipment_id", sa.Integer(), sa.ForeignKey("equipment.id"), nullable=False),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("inspector_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("engineer_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("checklist_template_id", sa.Integer(), sa.ForeignKey("checklist_templates.id")),
        sa.Column("inspection_type", sa.String(120), nullable=False),
        sa.Column("inspection_date", sa.Date(), nullable=False),
        sa.Column("conclusion", inspection_conclusion),
        sa.Column("technical_description", sa.Text()),
        sa.Column("non_conformities", sa.Text()),
        sa.Column("recommendations", sa.Text()),
        sa.Column("correction_deadline", sa.Date()),
        sa.Column("photos", sa.Text()),
        sa.Column("technical_signature_path", sa.String(255)),
        sa.Column("art_number", sa.String(120)),
        sa.Column("status", inspection_status, default="rascunho"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_inspections_company_id", "inspections", ["company_id"])
    op.create_index("ix_inspections_equipment_id", "inspections", ["equipment_id"])
    op.create_index("ix_inspections_status", "inspections", ["status"])

    op.create_table(
        "inspection_checklist_answers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("inspection_id", sa.Integer(), sa.ForeignKey("inspections.id"), nullable=False),
        sa.Column("checklist_item_id", sa.Integer(), sa.ForeignKey("checklist_items.id"), nullable=False),
        sa.Column("answer", answer_status, nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("evidence_path", sa.String(255)),
    )
    op.create_index("ix_inspection_checklist_answers_inspection_id", "inspection_checklist_answers", ["inspection_id"])

    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("inspection_id", sa.Integer(), sa.ForeignKey("inspections.id"), nullable=False),
        sa.Column("report_number", sa.String(80), nullable=False, unique=True),
        sa.Column("version", sa.Integer(), default=1),
        sa.Column("html_content", sa.Text(), nullable=False),
        sa.Column("pdf_path", sa.String(255)),
        sa.Column("document_hash", sa.String(128)),
        sa.Column("issued_at", sa.DateTime(timezone=True)),
        sa.Column("issued_by_id", sa.Integer(), sa.ForeignKey("users.id")),
        sa.Column("status", report_status, default="rascunho"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_reports_inspection_id", "reports", ["inspection_id"])


def downgrade() -> None:
    op.drop_table("reports")
    op.drop_table("inspection_checklist_answers")
    op.drop_table("inspections")
    op.drop_table("checklist_items")
    op.drop_table("checklist_templates")
    op.drop_table("equipment")
    op.drop_table("users")
    op.drop_table("companies")
    for enum_name in [
        "reportstatus",
        "checklistanswerstatus",
        "inspectionstatus",
        "inspectionconclusion",
        "equipmentstatus",
        "equipmenttype",
        "userrole",
    ]:
        sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)
