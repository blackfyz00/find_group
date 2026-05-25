// components/circle/useBudget.ts
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';
import type { BudgetBreakdown, Contribution } from '../../types/budget';
import { fetchBudgetBreakdown } from '../../api/budget';

export function useBudgetBreakdown() {
  const route = useRoute();
  const isLoading = ref(true);
  const breakdown = ref<BudgetBreakdown | null>(null);
  const roomId = computed(() => route.params.id as string);

  const loadData = async () => {
    isLoading.value = true;
    try {
      breakdown.value = await fetchBudgetBreakdown(roomId.value);
    } catch (err) {
      console.error('Failed to load breakdown:', err);
    } finally {
      isLoading.value = false;
    }
  };

  const formatCurrency = (value: number) => {
    const currency = breakdown.value?.budget.currency || 'RUB';
    return new Intl.NumberFormat('ru-RU', {
      style: 'currency',
      currency,
      maximumFractionDigits: 0
    }).format(value);
  };

  const getInitials = (name: string) => {
    if (!name) return '';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
  };

  return {
    isLoading,
    breakdown,
    roomId,
    loadData,
    formatCurrency,
    getInitials
  };
}