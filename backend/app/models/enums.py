from __future__ import annotations

from enum import Enum


class StrEnum(str, Enum):
    pass


class UserRole(StrEnum):
    admin = "admin"
    engenheiro = "engenheiro"
    tecnico = "tecnico"
    cliente = "cliente"


class EquipmentType(StrEnum):
    munck = "munck"
    ponte_rolante = "ponte_rolante"
    empilhadeira = "empilhadeira"
    compressor = "compressor"
    vaso_pressao = "vaso_pressao"
    caldeira = "caldeira"
    maquina_nr12 = "maquina_nr12"
    spda = "spda"
    outro = "outro"


class EquipmentStatus(StrEnum):
    regular = "regular"
    vencendo = "vencendo"
    vencido = "vencido"
    interditado = "interditado"


class InspectionConclusion(StrEnum):
    aprovado = "aprovado"
    aprovado_com_restricoes = "aprovado_com_restricoes"
    reprovado = "reprovado"


class InspectionStatus(StrEnum):
    rascunho = "rascunho"
    em_revisao = "em_revisao"
    finalizado = "finalizado"
    cancelado = "cancelado"


class ChecklistAnswerStatus(StrEnum):
    conforme = "conforme"
    nao_conforme = "nao_conforme"
    nao_aplicavel = "nao_aplicavel"


class ReportStatus(StrEnum):
    rascunho = "rascunho"
    emitido = "emitido"
    cancelado = "cancelado"
