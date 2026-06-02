from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import select

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.checklist import ChecklistItem, ChecklistTemplate
from app.models.company import Company
from app.models.equipment import Equipment
from app.models.enums import EquipmentStatus, EquipmentType, UserRole
from app.models.user import User


def seed() -> None:
    db = SessionLocal()
    try:
        if db.scalar(select(User).where(User.email == "admin@apexengenharia.com.br")):
            return

        company = Company(
            legal_name="Indústria Exemplo S.A.",
            trade_name="Cliente Exemplo",
            cnpj="12.345.678/0001-90",
            address="Av. das Normas, 1000",
            city="Cuiabá",
            state="MT",
            phone="(65) 3000-0000",
            email="seguranca@clienteexemplo.com.br",
            responsible="Maria Responsável",
            notes="Empresa exemplo para demonstração do Apex Inspect.",
        )
        db.add(company)
        db.flush()

        admin = User(
            name="Administrador Apex",
            email="admin@apexengenharia.com.br",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.admin,
        )
        engineer = User(
            name="Eng. Responsável",
            email="engenheiro@apexengenharia.com.br",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.engenheiro,
        )
        client = User(
            name="Cliente Exemplo",
            email="cliente@exemplo.com.br",
            hashed_password=get_password_hash("admin123"),
            role=UserRole.cliente,
            company_id=company.id,
        )
        db.add_all([admin, engineer, client])
        db.flush()

        equipment = [
            Equipment(
                company_id=company.id,
                type=EquipmentType.munck,
                name="Caminhão Munck 01",
                manufacturer="Hyva",
                model="HB 120",
                serial_number="MNK-001",
                asset_tag="PAT-1001",
                location="Pátio operacional",
                capacity="12 t",
                manufacture_year=2020,
                applicable_standard="NR-11",
                inspection_periodicity_months=12,
                last_inspection_date=date.today() - timedelta(days=340),
                next_inspection_date=date.today() + timedelta(days=25),
                status=EquipmentStatus.vencendo,
            ),
            Equipment(
                company_id=company.id,
                type=EquipmentType.vaso_pressao,
                name="Vaso de Pressão VP-02",
                manufacturer="Atlas",
                model="VPX",
                serial_number="VP-002",
                asset_tag="PAT-2010",
                location="Casa de compressores",
                capacity="250 L",
                manufacture_year=2018,
                applicable_standard="NR-13",
                inspection_periodicity_months=12,
                last_inspection_date=date.today() - timedelta(days=420),
                next_inspection_date=date.today() - timedelta(days=55),
                status=EquipmentStatus.vencido,
            ),
        ]
        db.add_all(equipment)

        templates = [
            ("Laudo NR-11 Caminhão Munck", EquipmentType.munck, "NR-11", ["Documentação operacional disponível", "Sistema hidráulico sem vazamentos", "Dispositivos de segurança funcionais", "Sinalização e identificação legíveis"]),
            ("Laudo NR-11 Ponte Rolante", EquipmentType.ponte_rolante, "NR-11", ["Talha e gancho íntegros", "Limitadores operacionais testados", "Trilhos e estruturas sem deformações", "Comandos e botoeiras funcionais"]),
            ("Laudo NR-11 Empilhadeira", EquipmentType.empilhadeira, "NR-11", ["Freios testados", "Torre e garfos sem trincas", "Sinal sonoro e luminoso funcionais", "Operador habilitado"]),
            ("Laudo NR-13 Compressor/Vaso de Pressão", EquipmentType.vaso_pressao, "NR-13", ["Prontuário do vaso disponível", "Válvula de segurança calibrada", "Manômetro funcional", "Integridade externa sem corrosão crítica"]),
            ("Apreciação de Risco NR-12", EquipmentType.maquina_nr12, "NR-12", ["Inventário da máquina registrado", "Zonas de perigo identificadas", "Proteções físicas instaladas", "Sistema de emergência funcional"]),
            ("Laudo SPDA", EquipmentType.spda, "NBR 5419", ["Captores inspecionados", "Descidas conectadas", "Medição de aterramento registrada", "Equalização verificada"]),
        ]
        for name, equipment_type, standard, items in templates:
            template = ChecklistTemplate(name=name, equipment_type=equipment_type, standard=standard)
            template.items = [
                ChecklistItem(position=index + 1, section="Inspeção visual e funcional", requirement=item, reference=standard)
                for index, item in enumerate(items)
            ]
            db.add(template)

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
