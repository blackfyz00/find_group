<template>
  <section class="chart-section">
    <div class="chart-wrapper">
      <!-- Основной SVG круг -->
      <div class="donut-chart" ref="chartRef">
        <svg viewBox="0 0 400 400" class="donut-svg" role="img" aria-label="Диаграмма вкладов участников">
          <!-- Фоновый круг -->
          <circle 
            cx="200" 
            cy="200" 
            r="150" 
            fill="none" 
            stroke="var(--chart-bg)" 
            stroke-width="40" 
          />
          
          <!-- Сегменты участников -->
          <g v-for="segment in segments" :key="segment.contribution.id">
            <path
              :d="segment.path"
              :fill="segment.contribution.color"
              class="chart-segment"
              :class="{ 
                'highlighted': highlightedId === segment.contribution.id,
                'new-segment': newContributionId === segment.contribution.id 
              }"
              @mouseenter="$emit('highlight', segment.contribution.id)"
              @mouseleave="$emit('highlight', null)"
              @click="$emit('select', segment.contribution)"
              :aria-label="`${segment.contribution.participant_name}: ${formatCurrency(segment.contribution.amount)}`"
            />
          </g>
          
          <!-- Текст в центре -->
          <foreignObject x="50" y="50" width="300" height="300" class="chart-center">
            <div xmlns="http://www.w3.org/1999/xhtml" class="center-content">
              <span class="center-label">Всего</span>
              <span class="center-amount">{{ safeBreakdown ? formatCurrency(safeBreakdown.budget.current) : '...' }}</span>
              <span class="center-sub" v-if="safeBreakdown">
                из {{ formatCurrency(safeBreakdown.budget.limit) }}
              </span>
            </div>
          </foreignObject>
        </svg>
      </div>
      
      <!-- Легенда (видна на мобильных) -->
      <div class="chart-legend-mobile">
        <div 
          v-for="c in safeContributions" 
          :key="c.id"
          class="legend-item"
          @click="$emit('select', c)"
          role="button"
          tabindex="0"
        >
          <span class="legend-dot" :style="{ backgroundColor: c.color }"></span>
          <span class="legend-name">{{ c.participant_name }}</span>
          <span class="legend-percent">{{ c.percentage.toFixed(1) }}%</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useDonutChart } from '../../utils/circle';
import type { BudgetBreakdown, Contribution } from '../../types/budget';

const props = defineProps<{
  breakdown: BudgetBreakdown | null;
  highlightedId: string | null;
  newContributionId: string | null;
  formatCurrency: (val: number) => string;
}>();

defineEmits<{
  (e: 'highlight', id: string | null): void;
  (e: 'select', contribution: Contribution): void;
}>();

// Безопасные вычисления, чтобы не ломать верстку до загрузки данных
const safeBreakdown = computed(() => props.breakdown);
const safeContributions = computed(() => props.breakdown?.contributions || []);

// Генерация сегментов для SVG
const segments = useDonutChart(safeContributions);
</script>

<style scoped>
.chart-section { 
  display: flex; 
  justify-content: center; 
  align-items: center; 
  padding: 1rem 0;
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
  overflow: visible; /* Чтобы тени/обводки не обрезались */
}

.chart-segment { 
  cursor: pointer; 
  transition: opacity 0.2s, filter 0.2s, transform 0.2s; 
  outline: none; 
}

.chart-segment:hover,
.chart-segment.highlighted { 
  filter: brightness(1.1); 
  stroke: white; 
  stroke-width: 2px;
  z-index: 2;
}

.chart-segment.new-segment {
  animation: pulse 1s ease-in-out;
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
  line-height: 1.2;
}

.center-sub { 
  font-size: 0.75rem; 
  color: var(--text-secondary); 
}

/* Мобильная легенда */
.chart-legend-mobile { 
  display: flex; 
  flex-wrap: wrap; 
  gap: 0.75rem; 
  margin-top: 1.5rem; 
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
  transition: transform 0.2s, box-shadow 0.2s; 
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

.legend-item:hover { 
  transform: scale(1.05); 
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.legend-dot { 
  width: 12px; 
  height: 12px; 
  border-radius: 50%; 
  flex-shrink: 0; 
}

.legend-name { 
  color: var(--text-primary); 
  max-width: 120px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.legend-percent { 
  color: var(--text-secondary); 
  font-weight: 600; 
}

@keyframes pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.02); }
  100% { transform: scale(1); }
}
</style>