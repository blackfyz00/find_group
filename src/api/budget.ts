// src/api/budget.ts
import type { BudgetBreakdown, Contribution } from '@/types/budget';

// Генератор цветов
const colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#6366F1'];

export async function fetchBudgetBreakdown(roomId: string): Promise<BudgetBreakdown> {
  // Имитация задержки сети
  await new Promise((resolve) => setTimeout(resolve, 600));

  const now = new Date();

  // Формируем данные строго по интерфейсу BudgetBreakdown
  const mockData: BudgetBreakdown = {
    // 1. Объект budget (обязателен по типу)
    budget: {
      current: 125000,   // Сумма совпадает с суммой всех взносов ниже для консистентности
      limit: 200000,     // Целевая сумма
      currency: 'RUB',
    },
    
    // 2. Массив contributions
    contributions: [
      {
        id: 'c_1',
        participant_id: 'u_1',
        participant_name: 'Алексей Иванов',
        amount: 50000,
        percentage: 40,
        color: colors[0] as string,
        transactions_count: 3,
        last_contribution: now.toISOString(),
        top_category: 'Продукты', 
        avg_transaction: 16666.67
      },
      {
        id: 'c_2',
        participant_id: 'u_2',
        participant_name: 'Мария Петрова',
        amount: 35000,
        percentage: 28,
        color: colors[1] as string,
        transactions_count: 2,
        last_contribution: new Date(now.getTime() - 3600000 * 5).toISOString(),
        top_category: 'Интернет',
        avg_transaction: 17500.00
      },
      {
        id: 'c_3',
        participant_id: 'u_3',
        participant_name: 'Дмитрий Сидоров',
        amount: 25000,
        percentage: 20,
        color: colors[2] as string,
        transactions_count: 1,
        last_contribution: new Date(now.getTime() - 3600000 * 24 * 2).toISOString(),
        top_category: 'ЖКХ',
        avg_transaction: 25000.00
      },
      {
        id: 'c_4',
        participant_id: 'u_4',
        participant_name: 'Елена Смирнова',
        amount: 15000,
        percentage: 12,
        color: colors[3] as string,
        transactions_count: 4,
        last_contribution: new Date(now.getTime() - 3600000 * 48).toISOString(),
        top_category: 'Бытовая химия',
        avg_transaction: 3750.00
      },
    ],
    // Поле categories_summary удалено, так как его нет в интерфейсе BudgetBreakdown.
    // Если оно нужно, добавьте его в src/types/budget.ts сначала.
  };

  /* 
  // Реальный запрос
  const response = await fetch(`http://localhost:8000/api/rooms/${roomId}/budget/breakdown`);
  if (!response.ok) throw new Error('Failed to fetch breakdown');
  return await response.json();
  */

  return mockData;
}