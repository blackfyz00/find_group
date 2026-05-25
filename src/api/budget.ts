// api/budget.ts
import type { BudgetBreakdown } from '../types/budget';
import { API_URL } from '../utils/ip_get';

export const fetchBudgetBreakdown = async (roomId: string): Promise<BudgetBreakdown> => {
  const token = localStorage.getItem('token'); // Проверьте имя ключа!
  
  if (!token) {
    console.warn('No auth token found in localStorage');
  }

  const url = `${API_URL}/rooms/${roomId}/breakdown`; 
  console.log('Fetching:', url);

  const response = await fetch(url, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    }
  });

  // Сначала получаем текст, чтобы понять, что пришло (JSON или HTML ошибки)
  const text = await response.text();
  console.log('Raw Server Response:', text);

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${text}`);
  }

  try {
    return JSON.parse(text);
  } catch (e) {
    throw new Error(`Failed to parse JSON. Response was: ${text.substring(0, 100)}...`);
  }
};