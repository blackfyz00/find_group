// src/types/budget.ts

export interface BudgetInfo {
  current: number;   // Текущая собранная сумма
  limit: number;     // Целевая сумма
  currency: string;  // Код валюты, например 'RUB'
}

export interface CategorySummary {
  name: string;
  amount: number;
  color: string;
}

export interface RawContribution {
  id: number;
  room_id: number;
  user_id: number;
  amount: number;
  category: string | null;
  comment: string | null;
  beneficiary_ids: number[];
  created_at: string; // ISO дата
}

export interface BudgetBreakdown {
  budget: BudgetInfo;
  contributions: Contribution[];
  categories_summary?: CategorySummary[];
  raw_contributions: RawContribution[];
}

export interface Contribution {
  id: string;
  participant_id: string;
  participant_name: string;
  participant_avatar?: string;
  amount: number;
  percentage: number;
  color: string;
  transactions_count: number;
  last_contribution: string; 
  top_category?: string;
  avg_transaction?: number;
}