<template>
  <div class="center-visualizer">
    <div
      class="amount-circle"
      @click="$emit('click')"
      role="button"
      tabindex="0"
      @keydown.enter="$emit('click')"
      :style="{ width: size + 'px', height: size + 'px' }"
    >
      <div class="circle-content">
        <span class="label">Бюджет</span>
        <span class="amount">{{ formattedAmount }}</span>
        <span class="sub-amount">из {{ formatCurrency(maxAmount) }}</span>
      </div>

      <!-- Размеры SVG теперь привязаны к переменной size -->
      <svg 
        class="progress-ring" 
        :width="size" 
        :height="size" 
        aria-hidden="true"
      >
        <circle
          class="progress-ring__circle-bg"
          stroke-width="12"
          fill="transparent"
          :r="radius"
          :cx="center"
          :cy="center"
        />
        <circle
          class="progress-ring__circle-fill"
          stroke-width="12"
          fill="transparent"
          :r="radius"
          :cx="center"
          :cy="center"
          :style="{ 
            strokeDasharray: circumference, 
            strokeDashoffset: circleOffset 
          }"
        />
      </svg>
    </div>
    <p class="visualizer-hint">Нажмите на круг для деталей</p>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps<{
  currentAmount: number;
  maxAmount: number;
  currency: string;
}>();

defineEmits<{
  (e: 'click'): void;
}>();

// --- НАСТРОЙКИ РАЗМЕРА ---
const size = 200; // Измените это число (было 280), чтобы поменять размер всего компонента
const strokeWidth = 12;
const padding = strokeWidth / 2; // Отступ, чтобы обводка не обрезалась краями SVG

// Вычисляем радиус и центр динамически на основе размера
const center = size / 2;
const radius = center - padding; 
const circumference = 2 * Math.PI * radius;
// -------------------------

const formatCurrency = (value: number) =>
  new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: props.currency,
    maximumFractionDigits: 0,
  }).format(value);

const formattedAmount = computed(() => formatCurrency(props.currentAmount));

const circleOffset = computed(() => {
  if (props.maxAmount === 0) return circumference;
  const progress = Math.min(props.currentAmount / props.maxAmount, 1);
  return circumference - progress * circumference;
});
</script>

<style scoped>
.center-visualizer {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 0;
}

.amount-circle {
  position: relative;
  /* Width и Height теперь задаются инлайн через :style в шаблоне */
  cursor: pointer;
  transition: transform 0.2s;
}

.amount-circle:active {
  transform: scale(0.98);
}

.circle-content {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 2;
  gap: 4px;
  /* Адаптируем шрифт под размер, если нужно */
  pointer-events: none; /* Чтобы клики проходили сквозь текст на div */
}

.label {
  font-size: 12px; /* Чуть уменьшили шрифт для компактности */
  color: var(--t-gray-text);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.amount {
  font-size: 28px; /* Уменьшили шрифт суммы пропорционально кругу */
  font-weight: 800;
  color: var(--t-black);
  line-height: 1;
}

.sub-amount {
  font-size: 12px;
  color: var(--t-gray-text);
}

.progress-ring {
  position: absolute;
  inset: 0;
  transform: rotate(-90deg);
  z-index: 1;
  /* Убрали фиксированные width/height из CSS, так как они в шаблоне */
}

.progress-ring__circle-bg {
  stroke: var(--t-gray-bg);
}

.progress-ring__circle-fill {
  stroke: var(--t-yellow);
  stroke-linecap: round;
  /* stroke-dasharray теперь задается инлайн в шаблоне для точности */
  transition: stroke-dashoffset 1s ease-in-out;
}

.visualizer-hint {
  margin-top: 15px; /* Чуть меньше отступ */
  font-size: 10px;
  color: var(--t-gray-text);
}

@media (prefers-color-scheme: dark) {
  .amount { color: #fff; }
}
</style>