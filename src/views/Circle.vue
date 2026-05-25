<template>
  <div class="breakdown-page">
    
    <!-- Хедер -->
    <BreakdownHeader 
      @back="goBack" 
      @add="openAddModal" 
    />

    <!-- Основной контент -->
    <main class="breakdown-content" v-if="breakdown">
      
      <!-- График (Левая колонка на десктопе, верхняя на мобильном) -->
      <DonutChart
        :breakdown="breakdown"
        :highlighted-id="highlightedId"
        :new-contribution-id="newContributionId"
        :format-currency="formatCurrency"
        @highlight="highlightedId = $event"
        @select="openDetails" 
      />

      <ContributorsList
        :contributions="breakdown.contributions"
        :highlighted-id="highlightedId"
        :format-currency="formatCurrency"
        :get-initials="getInitials"
        @highlight="highlightedId = $event"
        @select="openDetails" 
      />

    </main>

    <!-- Состояние загрузки -->
    <div v-else-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>Загрузка данных о вкладах...</p>
    </div>

    <!-- Модалка добавления -->
    <AddContributionModal
      v-model="isModalOpen" 
      :room-id="roomId"
      :currency="breakdown?.budget.currency"
      :participants="mappedParticipants"
      @submitted="handleContributionSubmitted"
      @closed="onModalClosed"
    />

    <ContributorDetailsModal
      :show="!!selectedContributor"
      :contributor="selectedContributor"
      :all-payments="(breakdown as any)?.raw_contributions || []"
      :participants="mappedParticipants"
      :format-currency="formatCurrency"
      @close="selectedContributor = null"
    />

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useBudgetBreakdown } from '../components/circle/useBudget'; // Импорт нашего composable
import ContributorDetailsModal from './ContributorDetails.vue';

// Импорт новых компонентов
import BreakdownHeader from '../components/circle/breakdown.vue';
import DonutChart from '../components/circle/donutChart.vue';
import ContributorsList from '../components/circle/contributorsList.vue';
import AddContributionModal from './AddContributors.vue'; // Ваш существующий компонент модалки
import { API_URL } from '@/utils/ip_get';

const router = useRouter();

// Используем логику из composable
const { 
  isLoading, 
  breakdown, 
  roomId, 
  loadData, 
  formatCurrency, 
  getInitials 
} = useBudgetBreakdown();

const selectedContributor = ref(null);

// Функция для клика по списку
const openDetails = (contrib: any) => {
  selectedContributor.value = contrib;
};

// Локальное состояние страницы
const isModalOpen = ref(false);
const highlightedId = ref<string | null>(null);
const newContributionId = ref<string | null>(null);

// Подготовка данных для модалки
const mappedParticipants = computed(() => {
  if (!breakdown.value) return [];
  return breakdown.value.contributions.map(c => ({
    id: c.participant_id || c.id,
    name: c.participant_name,
    avatar: c.participant_avatar
  }));
});

onMounted(loadData);

// --- Методы ---

const goBack = () => router.back();

const selectContributor = (contrib: any) => {
  // Здесь можно добавить роутинг на детали участника или открытие истории
  console.log('Selected:', contrib.participant_name);
};

const openAddModal = () => isModalOpen.value = true;

const onModalClosed = () => {
  newContributionId.value = null;
};

// В родительском компоненте
const handleContributionSubmitted = async (payload: any) => {
  const token = localStorage.getItem('token');
  
  // Гарантируем наличие ID (берем из payload или из composable)
  const currentRoomId = payload.room_id || roomId.value;

  if (!currentRoomId || currentRoomId === 'undefined') {
    alert('Ошибка: ID комнаты не определен');
    return;
  }

  isModalOpen.value = false; // Закрываем модалку сразу для UX (или после try)

  try {
    const response = await fetch(`${API_URL}/rooms/${currentRoomId}/budget/contributions`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}` 
      },
      body: JSON.stringify({
        category: payload.category,
        amount: payload.amount,
        comment: payload.comment || '',
        payer_id: payload.payer_id,
        beneficiary_ids: payload.beneficiary_ids
      })
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      // FastAPI возвращает ошибку в поле detail
      throw new Error(errorData.detail || `Ошибка сервера: ${response.status}`);
    }
    
    const result = await response.json();
    
    // Обновляем данные на странице
    await loadData();
    
    // Подсветка нового вклада (если нужно)
    if (result.id) {
      newContributionId.value = String(result.id);
      setTimeout(() => { newContributionId.value = null; }, 3000);
    }
    
  } catch (error: any) {
    console.error('Submission error:', error);
    alert(error.message || 'Не удалось сохранить вклад');
    isModalOpen.value = true; // Открываем обратно, если произошла ошибка
  }
};
</script>

<style scoped>
/* Глобальные переменные лучше вынести в app.css, но оставим здесь для автономности */
.breakdown-page {
  min-height: 100vh;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
}

/* Сетка контента */
.breakdown-content {
  display: grid;
  grid-template-columns: 1fr; /* По умолчанию одна колонка (мобильные) */
  gap: 1.5rem;
  padding: 1.5rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  flex: 1;
}

/* Спиннер загрузки */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 1rem;
  color: var(--text-secondary, #64748b);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Адаптив для десктопа */
@media (min-width: 768px) {
  .breakdown-content {
    grid-template-columns: 1fr 1.2fr; /* График уже, список шире */
    padding: 2rem;
    align-items: start; /* Чтобы не растягивались по высоте */
  }
}
</style>