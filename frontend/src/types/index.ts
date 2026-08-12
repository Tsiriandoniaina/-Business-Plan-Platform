// Types miroir des modèles backend (voir backend/app/models/*.py)

export type Role = "CLIENT" | "CONSULTANT" | "DIRECTION";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export type ProjectStatus =
  | "DRAFT"
  | "IN_PROGRESS"
  | "SUBMITTED"
  | "APPROVED"
  | "REJECTED";

export interface Project {
  id: number;
  name: string;
  sector: string | null;
  description: string | null;
  client_id: number;
  consultant_id: number;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
  client: User | null;
  consultant: User | null;
  // présents seulement quand with_relations=true côté API
  questionnaire?: Questionnaire | null;
  hypothesis?: Hypothesis | null;
  business_plans_count?: number;
}

export interface QuestionnaireField {
  key: string;
  label: string;
  type: "text" | "longtext" | "number" | "date";
  required?: boolean;
}

export interface QuestionnaireSection {
  label: string;
  fields: QuestionnaireField[];
}

export type QuestionnaireSchema = Record<string, QuestionnaireSection>;

export interface Questionnaire {
  id: number;
  project_id: number;
  data: Record<string, string | number | null>;
  schema: QuestionnaireSchema;
  completed: boolean;
  completed_at: string | null;
  updated_at: string;
}

export interface Hypothesis {
  id: number;
  project_id: number;
  horizon_years: number;
  currency: string;
  initial_revenue: number;
  growth_rate: number;
  revenue_segments: { name: string; share: number }[];
  fixed_costs_yearly: number;
  variable_cost_ratio: number;
  initial_investment: number;
  investment_lifespan_years: number;
  depreciation_years: number;
  equity: number;
  loan_amount: number;
  loan_rate: number;
  loan_duration_years: number;
  grace_period_months: number;
  dso_days: number;
  dpo_days: number;
  inventory_days: number;
  tax_rate: number;
  updated_at: string;
}

export interface FinancialYearResult {
  id: number;
  project_id: number;
  year_index: number;
  year_label: string;
  revenue: number;
  variable_costs: number;
  fixed_costs: number;
  depreciation: number;
  ebitda: number;
  ebit: number;
  interest: number;
  taxable_income: number;
  tax: number;
  net_income: number;
  cash_flow: number;
  cumulative_cash_flow: number;
  bfr: number;
  inventory_value: number;
  receivables: number;
  payables: number;
  loan_balance: number;
  loan_principal_repayment: number;
  loan_interest_payment: number;
  break_even_revenue: number;
  break_even_units_equivalent: number;
  computed_at: string;
}

export interface FinancingPlanSummary {
  capex: number;
  equity: number;
  loan: number;
  total_resources: number;
  funding_gap: number;
}

export interface FinancialData {
  years: FinancialYearResult[];
  financing_plan: FinancingPlanSummary;
}

export type BPSectionKey =
  | "executive_summary"
  | "project_presentation"
  | "market_analysis"
  | "swot"
  | "commercial_strategy"
  | "financial_analysis"
  | "conclusion";

export interface BPSectionContent {
  content: string;
  source: "AI" | "HUMAN";
  updated_at: string;
}

export interface BusinessPlan {
  id: number;
  project_id: number;
  version: number;
  status: string;
  sections: Partial<Record<BPSectionKey, BPSectionContent>>;
  section_labels: Record<BPSectionKey, string>;
  created_at: string;
  updated_at: string;
}

export type ValidationDecision = "APPROVED" | "REJECTED";

export interface Validation {
  id: number;
  project_id: number;
  director: User | null;
  decision: ValidationDecision;
  comments: string | null;
  decided_at: string;
}

export interface DashboardStats {
  total_projects: number;
  by_status: Record<ProjectStatus, number>;
  consultants: number;
  clients: number;
  validations: { approved: number; rejected: number };
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
}
