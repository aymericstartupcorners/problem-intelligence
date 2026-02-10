export interface Problem {
  id: string;
  title: string;
  problem: string;
  description: string;
  country: string;
  region: string;
  industry: string;
  ai_summary: string;
  tags: string[];
  tam_value: number | null;
  confidence_score: number;
  mention_count: number;
  estimated_cost: number;
  no_code_feasible: boolean;
  evidence_snippets: string[];
  willingness_to_pay: string[];
  tam_analysis: string;
  technical_complexity: number;
  development_time: string;
  team_size: string;
  mvp_feasibility: string;
  tech_stack: string[];
  ai_tools: string[];
  data_source: string;
  market_size: string;
  problem_frequency: string;
  price_point: string;
}
