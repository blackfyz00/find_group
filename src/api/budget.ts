// src/api/budget.ts
import type { BudgetBreakdown } from '@/types/budget';

// Генератор случайных цветов для демо
const colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

export async function fetchBudgetBreakdown(roomId: string): Promise<BudgetBreakdown> {
  // Имитация задержки сети (как будто запрос к FastAPI)
  await new Promise((resolve) => setTimeout(resolve, 800));

  // МОКОВЫЕ ДАННЫЕ (Удалите это, когда подключите реальный API)
  const mockData: BudgetBreakdown = {
    budget: {
      current: 125000,
      limit: 200000,
      currency: 'RUB',
    },
    contributions: [
      {
        id: '1',
        participant_id: 'u_1',
        participant_name: 'Алексей Иванов',
        amount: 50000,
        percentage: 40,
        color: colors[0] as string,
        transactions_count: 3,
        last_contribution: new Date().toISOString(),
      },
      {
        id: '2',
        participant_id: 'u_2',
        participant_name: 'Мария Петрова',
        amount: 35000,
        percentage: 28,
        color: colors[1] as string,
        transactions_count: 2,
        last_contribution: new Date(Date.now() - 3600000 * 5).toISOString(), // 5 часов назад
      },
      {
        id: '3',
        participant_id: 'u_3',
        participant_name: 'Дмитрий Сидоров',
        amount: 25000,
        percentage: 20,
        color: colors[2] as string,
        transactions_count: 1,
        last_contribution: new Date(Date.now() - 3600000 * 24 * 2).toISOString(), // 2 дня назад
      },
      {
        id: '4',
        participant_id: 'u_4',
        participant_name: 'Елена Смирнова',
        amount: 15000,
        percentage: 12,
        color: colors[3] as string,
        transactions_count: 4,
        last_contribution: new Date(Date.now() - 3600000 * 48).toISOString(),
      },
    ],
  };

  // Здесь будет реальный запрос, когда появится FastAPI:
  /*
  const response = await fetch(`http://localhost:8000/api/rooms/${roomId}/breakdown`);
  if (!response.ok) throw new Error('Failed to fetch breakdown');
  return await response.json();
  */

  return mockData;
}