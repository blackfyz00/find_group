<template>
  <section class="contributors-section">
    <h2 class="section-title">Участники</h2>
    
    <div class="contributors-list">
      <div
        v-for="contrib in contributions"
        :key="contrib.id"
        class="contributor-card"
        :class="{ active: highlightedId === contrib.id }"
        role="button"
        tabindex="0"
        @mouseenter="$emit('highlight', contrib.id)"
        @mouseleave="$emit('highlight', null)"
        @click="$emit('select', contrib)"
        @keydown.enter="$emit('select', contrib)"
        @keydown.space.prevent="$emit('select', contrib)"
      >
        <!-- Аватар -->
        <div class="contributor-avatar" :style="{ borderColor: contrib.color }">
          <img 
            v-if="contrib.participant_avatar"
            :src="contrib.participant_avatar" 
            :alt="contrib.participant_name"
            class="avatar-img"
            @error="handleImageError"
          />
          <span v-else class="avatar-fallback">{{ getInitials(contrib.participant_name) }}</span>
          <!-- Фоллбэк, если картинка битая -->
          <span v-if="contrib.participant_avatar" class="avatar-fallback hidden-by-default">{{ getInitials(contrib.participant_name) }}</span>
        </div>
        
        <!-- Информация -->
        <div class="contributor-info">
          <div class="contributor-header">
            <h3 class="contributor-name" :title="contrib.participant_name">
              {{ contrib.participant_name }}
            </h3>
            <span class="contributor-percent" :style="{ color: contrib.color }">
              {{ contrib.percentage.toFixed(1) }}%
            </span>
          </div>
          
          <div class="contributor-amount">
            {{ formatCurrency(contrib.amount) }}
          </div>
          
          <div class="contributor-meta">
            <span>{{ contrib.transactions_count }} транзакций</span>
            <span class="separator">•</span>
            <span>{{ formatRelativeTime(contrib.last_contribution) }}</span>
          </div>
          
          <!-- Прогресс-бар -->
          <div class="contributor-progress" aria-hidden="true">
            <div 
              class="progress-fill" 
              :style="{ width: `${contrib.percentage}%`, backgroundColor: contrib.color }"
            ></div>
          </div>
        </div>
      </div>

      <!-- Пустое состояние, если участников нет -->
      <div v-if="contributions.length === 0" class="empty-state">
        Пока нет участников
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { Contribution } from '../../types/budget';

const props = defineProps<{
  contributions: Contribution[];
  highlightedId: string | null;
  formatCurrency: (val: number) => string;
  getInitials: (name: string) => string;
}>();

defineEmits<{
  (e: 'highlight', id: string | null): void;
  (e: 'select', contribution: Contribution): void;
}>();

// Обработка ошибки загрузки картинки
const handleImageError = (event: Event) => {
  const img = event.target as HTMLImageElement;
  if (img) {
    img.style.display = 'none';
    // Показываем фоллбэк (он идет следом в DOM)
    const fallback = img.nextElementSibling as HTMLElement;
    if (fallback) {
      fallback.classList.remove('hidden-by-default');
    }
  }
};

// Форматирование относительного времени
const formatRelativeTime = (isoString?: string) => {
  if (!isoString) return '—';
  
  const date = new Date(isoString);
  if (isNaN(date.getTime())) return '—';

  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
  
  if (diffHours < 1) return 'только что';
  if (diffHours < 24) return `${diffHours} ч. назад`;
  
  return date.toLocaleDateString('ru-RU', { 
    day: 'numeric', 
    month: 'short' 
  });
};
</script>

<style scoped>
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

/* Карточка участника */
.contributor-card { 
  display: grid; 
  grid-template-columns: auto 1fr; /* Убрал auto справа, если там нет кнопки действий */
  align-items: center; 
  gap: 1rem; 
  padding: 1rem; 
  background: var(--card-bg); 
  border-radius: 16px; 
  border: 2px solid transparent; 
  cursor: pointer; 
  transition: all 0.2s ease; 
  animation: fadeIn 0.3s ease backwards; 
}

.contributor-card:hover, 
.contributor-card.active,
.contributor-card:focus-visible { 
  border-color: var(--border-color); 
  background: #f8fafc; 
  transform: translateY(-2px); 
  box-shadow: 0 4px 12px rgba(0,0,0,0.05); 
  outline: none;
}

/* Аватар */
.contributor-avatar { 
  position: relative;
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
  flex-shrink: 0;
}

.contributor-avatar img { 
  width: 100%; 
  height: 100%; 
  object-fit: cover; 
  display: block;
}

.avatar-fallback {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e2e8f0;
  color: #64748b;
}

.hidden-by-default {
  display: none;
}

/* Информация */
.contributor-info { 
  display: flex; 
  flex-direction: column; 
  gap: 0.25rem; 
  min-width: 0; /* Важно для text-overflow */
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

.separator {
  opacity: 0.5;
}

/* Прогресс-бар */
.contributor-progress { 
  height: 4px; 
  background: #e2e8f0; 
  border-radius: 2px; 
  overflow: hidden; 
  margin-top: 0.5rem; 
}

.progress-fill { 
  height: 100%; 
  border-radius: 2px; 
  transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1); 
}

.empty-state {
  text-align: center;
  padding: 2rem;
  color: var(--text-secondary);
  font-style: italic;
}

/* Анимации */
@keyframes fadeIn { 
  from { opacity: 0; transform: translateY(10px); } 
  to { opacity: 1; transform: translateY(0); } 
}

.contributor-card:nth-child(1) { animation-delay: 0.05s; }
.contributor-card:nth-child(2) { animation-delay: 0.1s; }
.contributor-card:nth-child(3) { animation-delay: 0.15s; }
.contributor-card:nth-child(4) { animation-delay: 0.2s; }
.contributor-card:nth-child(5) { animation-delay: 0.25s; }
</style>