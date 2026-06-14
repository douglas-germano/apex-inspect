export type Role = "admin" | "engenheiro" | "tecnico" | "cliente";

export type User = {
  id: number;
  name: string;
  email: string;
  role: Role;
  company_id?: number | null;
  consent_given_at?: string | null;
  privacy_policy_version?: string | null;
  anonymized_at?: string | null;
};

export type PrivacyInfo = {
  controller: string;
  dpo_name: string;
  dpo_email: string;
  privacy_policy_version: string;
  purpose: string;
  legal_basis: string;
  retention_months: number;
  rights: string[];
};

export type DataExport = {
  gerado_em: string;
  titular: Record<string, unknown>;
  finalidade_do_tratamento: string;
  base_legal: string;
  inspecoes_vinculadas: Record<string, unknown>[];
  encarregado_dpo: { nome: string; email: string };
};

export type Company = {
  id: number;
  legal_name: string;
  trade_name?: string;
  cnpj?: string;
  address?: string;
  city?: string;
  state?: string;
  phone?: string;
  email?: string;
  responsible?: string;
  notes?: string;
};

export type Equipment = {
  id: number;
  company_id: number;
  company_name?: string;
  type: string;
  name: string;
  manufacturer?: string;
  model?: string;
  serial_number?: string;
  asset_tag?: string;
  location?: string;
  capacity?: string;
  manufacture_year?: number;
  applicable_standard?: string;
  inspection_periodicity_months: number;
  last_inspection_date?: string;
  next_inspection_date?: string;
  status: string;
};

export type Inspection = {
  id: number;
  equipment_id: number;
  company_id: number;
  inspector_id: number;
  engineer_id?: number | null;
  checklist_template_id?: number | null;
  company_name?: string;
  equipment_name?: string;
  inspector_name?: string;
  engineer_name?: string;
  inspection_type: string;
  inspection_date: string;
  conclusion?: string;
  technical_description?: string;
  non_conformities?: string;
  recommendations?: string;
  correction_deadline?: string;
  photos?: string;
  technical_signature_path?: string;
  art_number?: string;
  status: string;
};

export type Report = {
  id: number;
  inspection_id: number;
  report_number: string;
  version: number;
  pdf_path?: string;
  document_hash?: string;
  issued_at?: string;
  status: string;
};

export type Dashboard = {
  total_companies: number;
  total_equipment: number;
  overdue_inspections: number;
  due_next_30_days: number;
  reports_issued_this_month: number;
  equipment_status: { status: string; total: number }[];
  upcoming_due: { equipment_id: number; equipment_name: string; company_name: string; next_inspection_date?: string; status: string }[];
};
