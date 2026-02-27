<template>
  <div class="breakdown-page">
    
    <!-- Хедер с навигацией -->
    <header class="breakdown-header">
      <button class="back-btn" @click="goBack" aria-label="Назад">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M19 12H5M12 19l-7-7 7-7"/>
        </svg>
      </button>
      <h1 class="page-title">Вклады в бюджет</h1>
      <div class="header-spacer"></div>
    </header>

    <!-- Основной контент -->
    <main class="breakdown-content" v-if="breakdown">
      
      <!-- Левая часть: Визуализация круга -->
      <section class="chart-section">
        <div class="chart-wrapper">
          <div class="donut-chart" ref="chartRef">
            <svg viewBox="0 0 400 400" class="donut-svg">
              <!-- Фон круга -->
              <circle
                cx="200"
                cy="200"
                r="150"
                fill="none"
                stroke="var(--chart-bg)"
                stroke-width="40"
              />
              
              <!-- Сегменты участников -->
              <g v-for="(segment, index) in segments" :key="segment.contribution.id">
                <path
                  :d="segment.path"
                  :fill="segment.contribution.color"
                  class="chart-segment"
                  :class="{ 'highlighted': highlightedId === segment.contribution.id }"
                  @mouseenter="highlightedId = segment.contribution.id"
                  @mouseleave="highlightedId = null"
                  @click="selectContributor(segment.contribution)"
                  role="button"
                  :aria-label="`${segment.contribution.participant_name}: ${formatCurrency(segment.contribution.amount)}`"
                />
              </g>
              
              <!-- Центральный текст -->
              <foreignObject x="50" y="50" width="300" height="300" class="chart-center">
                <div xmlns="http://www.w3.org/1999/xhtml" class="center-content">
                  <span class="center-label">Всего</span>
                  <span class="center-amount">{{ formatCurrency(breakdown.budget.current) }}</span>
                  <span class="center-sub">из {{ formatCurrency(breakdown.budget.limit) }}</span>
                </div>
              </foreignObject>
            </svg>
          </div>
          
          <!-- Легенда под кругом (для мобильных) -->
          <div class="chart-legend-mobile">
            <div 
              v-for="c in breakdown.contributions" 
              :key="c.id"
              class="legend-item"
              @click="selectContributor(c)"
            >
              <span class="legend-dot" :style="{ backgroundColor: c.color }"></span>
              <span class="legend-name">{{ c.participant_name }}</span>
              <span class="legend-percent">{{ c.percentage.toFixed(1) }}%</span>
            </div>
          </div>
        </div>
      </section>

      <!-- Правая часть: Список участников -->
      <section class="contributors-section">
        <h2 class="section-title">Участники</h2>
        
        <div class="contributors-list">
          <div
            v-for="contrib in breakdown.contributions"
            :key="contrib.id"
            class="contributor-card"
            :class="{ active: highlightedId === contrib.id }"
            @mouseenter="highlightedId = contrib.id"
            @mouseleave="highlightedId = null"
            @click="selectContributor(contrib)"
          >
            <div class="contributor-avatar" :style="{ borderColor: contrib.color }">
              <template v-if="contrib.participant_avatar">
                <img 
                  :src="contrib.participant_avatar" 
                  :alt="contrib.participant_name"
                  class="avatar-img"
                  @error="$event => ($event.target as HTMLImageElement).style.display = 'none'"
                />
                <span class="avatar-fallback">{{ getInitials(contrib.participant_name) }}</span>
              </template>
              <span v-else class="avatar-fallback">{{ getInitials(contrib.participant_name) }}</span>
            </div>
            
            <div class="contributor-info">
              <div class="contributor-header">
                <h3 class="contributor-name">{{ contrib.participant_name }}</h3>
                <span class="contributor-percent" :style="{ color: contrib.color }">
                  {{ contrib.percentage.toFixed(1) }}%
                </span>
              </div>
              
              <div class="contributor-amount">
                {{ formatCurrency(contrib.amount) }}
              </div>
              
              <div class="contributor-meta">
                <span>{{ contrib.transactions_count }} транзакций</span>
                <span>•</span>
                <span>{{ formatRelativeTime(contrib.last_contribution) }}</span>
              </div>
              
              <!-- Прогресс-бар вклада -->
              <div class="contributor-progress">
                <div 
                  class="progress-fill" 
                  :style="{ 
                    width: `${contrib.percentage}%`,
                    backgroundColor: contrib.color 
                  }"
                ></div>
              </div>
            </div>
            
            <button class="contributor-action" aria-label="Детали">
              <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 5l7 7-7 7"/>
              </svg>
            </button>
          </div>
        </div>
        
        <!-- Кнопка добавить вклад -->
        <button class="add-contribution-btn" @click="openAddModal">
          <span class="btn-icon">➕</span>
          <span>Добавить вклад</span>
        </button>
      </section>

    </main>

    <!-- Состояние загрузки -->
    <div v-else-if="isLoading" class="loading-state">
      <div class="spinner"></div>
      <p>Загрузка данных о вкладах...</p>
    </div>

    <!-- Модалка добавления (заготовка) -->
    <Teleport to="body">
      <div v-if="isModalOpen" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <h3>Добавить вклад</h3>
          <p>Форма добавления вклада...</p>
          <button class="t-button" @click="closeModal">Закрыть</button>
        </div>
      </div>
    </Teleport>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import type { BudgetBreakdown, Contribution } from '../types/budget';
import { fetchBudgetBreakdown } from '../api/budget';
// Убедитесь, что ваш композабл принимает ComputedRef или Ref
import { useDonutChart } from '../utils/circle'; 

const router = useRouter();
const route = useRoute();

// State
const isLoading = ref(true);
const error = ref<string | null>(null); // Добавили обработку ошибок
const breakdown = ref<BudgetBreakdown | null>(null);
const isModalOpen = ref(false);
const highlightedId = ref<string | null>(null);

// Реактивные данные для графика
// Важно: передаем computed, чтобы график пересчитывался при загрузке данных
const contributionsList = computed(() => breakdown.value?.contributions || []);
const segments = useDonutChart(contributionsList);

// Загрузка данных
const loadData = async () => {
  isLoading.value = true;
  error.value = null;
  try {
    const roomId = route.params.id as string;
    breakdown.value = await fetchBudgetBreakdown(roomId);
  } catch (err) {
    console.error('Failed to load breakdown:', err);
    error.value = 'Не удалось загрузить данные. Проверьте соединение.';
  } finally {
    isLoading.value = false;
  }
};

onMounted(loadData);

// === Хелперы (чистые функции, не зависящие от состояния компонента напрямую) ===
const formatCurrency = (value: number) => {
  // Безопасное получение валюты
  const currency = breakdown.value?.budget.currency || 'RUB';
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0
  }).format(value);
};

const formatRelativeTime = (isoString: string) => {
  const date = new Date(isoString);
  const now = new Date();
  const diffHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60));
  
  if (diffHours < 1) return 'только что';
  if (diffHours < 24) return `${diffHours}ч назад`;
  return date.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' });
};

const getInitials = (name: string) => {
  if (!name) return '';
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
};

// === Действия ===
const goBack = () => router.back();

const selectContributor = (contrib: Contribution) => {
  console.log('Selected:', contrib.participant_name);
  // Логика выбора
};

const openAddModal = () => isModalOpen.value = true;
const closeModal = () => isModalOpen.value = false;
</script>

<style scoped>
/* === Переменные === */
:root {
  --chart-bg: #e2e8f0;
  --card-bg: #ffffff;
  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --border-color: #e2e8f0;
}

/* === Страница === */
.breakdown-page {
  min-height: 100vh;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
}

/* === Хедер === */
.breakdown-header {
  display: flex;
  align-items: center;
  padding: 1rem 1.5rem;
  background: var(--card-bg);
  border-bottom: 1px solid var(--border-color);
  position: sticky;
  top: 0;
  z-index: 10;
}

.back-btn {
  background: none;
  border: none;
  padding: 0.5rem;
  cursor: pointer;
  color: var(--text-primary);
  border-radius: 50%;
  transition: background 0.2s;
}

.back-btn:hover {
  background: #f1f5f9;
}

.back-btn .icon {
  width: 24px;
  height: 24px;
}

.page-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.header-spacer {
  flex: 1;
}

/* === Контент === */
.breakdown-content {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1.5rem;
  padding: 1.5rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  flex: 1;
}

/* === Левая часть: Диаграмма === */
.chart-section {
  display: flex;
  justify-content: center;
  align-items: center;
}

.chart-wrapper {
  width: 100%;
  max-width: 400px;
}

.donut-chart {
  position: relative;
  aspect-ratio: 1;
}

.donut-svg {
  width: 100%;
  height: 100%;
  transform: rotate(0deg);
}

.chart-segment {
  cursor: pointer;
  transition: opacity 0.2s, filter 0.2s;
  outline: none;
}

.chart-segment:hover,
.chart-segment.highlighted {
  filter: brightness(1.1);
  stroke: white;
  stroke-width: 2;
}

.chart-center {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  pointer-events: none;
}

.center-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}

.center-label {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.center-amount {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
}

.center-sub {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

/* Легенда для мобильных */
.chart-legend-mobile {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 1rem;
  justify-content: center;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.75rem;
  background: var(--card-bg);
  border-radius: 100px;
  font-size: 0.875rem;
  cursor: pointer;
  transition: transform 0.2s;
}

.legend-item:hover {
  transform: scale(1.05);
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-name {
  color: var(--text-primary);
}

.legend-percent {
  color: var(--text-secondary);
  font-weight: 500;
}

/* === Правая часть: Список === */
.contributors-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.section-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.contributors-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.contributor-card {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: var(--card-bg);
  border-radius: 16px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
}

.contributor-card:hover,
.contributor-card.active {
  border-color: var(--border-color);
  background: #f8fafc;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

/* Аватар */
.contributor-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 1rem;
  color: var(--text-primary);
  background: #f1f5f9;
  border: 3px solid transparent;
  overflow: hidden;
}

.contributor-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* Инфо */
.contributor-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 0;
}

.contributor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.contributor-name {
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.contributor-percent {
  font-size: 0.875rem;
  font-weight: 600;
  flex-shrink: 0;
}

.contributor-amount {
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--text-primary);
}

.contributor-meta {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
  color: var(--text-secondary);
}

/* Прогресс-бар */
.contributor-progress {
  height: 4px;
  background: #e2e8f0;
  border-radius: 2px;
  overflow: hidden;
  margin-top: 0.25rem;
}

.progress-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.3s ease;
}

/* Кнопка действия */
.contributor-action {
  background: none;
  border: none;
  padding: 0.5rem;
  cursor: pointer;
  color: var(--text-secondary);
  border-radius: 50%;
  transition: all 0.2s;
}

.contributor-action:hover {
  background: #f1f5f9;
  color: var(--text-primary);
}

.contributor-action .icon {
  width: 20px;
  height: 20px;
}

/* Кнопка добавить */
.add-contribution-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 1rem;
  background: #f8fafc;
  border: 2px dashed var(--border-color);
  border-radius: 16px;
  color: var(--text-secondary);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.add-contribution-btn:hover {
  background: #f1f5f9;
  border-color: #cbd5e1;
  color: var(--text-primary);
}

.btn-icon {
  font-size: 1.25rem;
}

/* === Загрузка === */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 1rem;
  color: var(--text-secondary);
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

/* === Модалка === */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-content {
  background: white;
  padding: 1.5rem;
  border-radius: 16px;
  max-width: 400px;
  width: 100%;
}

/* === Адаптивность: Десктоп === */
@media (min-width: 768px) {
  .breakdown-content {
    grid-template-columns: 1fr 1.2fr;
    align-items: start;
    padding: 2rem;
  }
  
  .chart-legend-mobile {
    display: none; /* Скрываем на десктопе, там есть список справа */
  }
  
  .contributor-card {
    grid-template-columns: auto 1fr auto;
  }
}

/* === Анимации === */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.contributor-card {
  animation: fadeIn 0.3s ease backwards;
}

.contributor-card:nth-child(1) { animation-delay: 0.05s; }
.contributor-card:nth-child(2) { animation-delay: 0.1s; }
.contributor-card:nth-child(3) { animation-delay: 0.15s; }
.contributor-card:nth-child(4) { animation-delay: 0.2s; }
</style>