// src/types/budget.ts

export interface Contribution {
  id: string;
  participant_id: string;
  participant_name: string;
  participant_avatar?: string; // Опционально, может не быть
  amount: number;
  percentage: number; // Вычисляется на бэкенде или фронтенде, здесь ожидаем число
  color: string;      // HEX цвет для сегмента
  transactions_count: number;
  last_contribution: string; // ISO Date string (например, "2026-02-27T10:00:00Z")
}

export interface BudgetInfo {
  current: number;   // Текущая собранная сумма
  limit: number;     // Целевая сумма
  currency: string;  // Код валюты, например 'RUB'
}

export interface BudgetBreakdown {
  budget: BudgetInfo;
  contributions: Contribution[];
  // Можно добавить другие мета-данные, если понадобятся
}