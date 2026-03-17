<template>
  <Teleport to="body">
    <transition name="modal-fade">
      <div v-if="modelValue" class="modal-overlay" @click.self="$emit('update:modelValue', false)">
        <div class="modal-content">
          <div class="modal-header">
            <h3>Выберите дату</h3>
            <button class="close-btn" @click="$emit('update:modelValue', false)">✕</button>
          </div>
          
          <Calendar 
            mode="single"
            :initial-start="initialDate"
            :min-date="minDate"
            @confirm="onConfirm"
            @cancel="$emit('update:modelValue', false)"
          />
        </div>
      </div>
    </transition>
  </Teleport>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import Calendar from '../Calendar.vue';

interface Props {
  modelValue: boolean;
  activeField: 'start' | 'end' | null;
  startDate: string;
  endDate: string;
}

const props = defineProps<Props>();
const emit = defineEmits<{
  (e: 'update:modelValue', val: boolean): void;
  (e: 'confirm', field: 'start' | 'end', date: string): void;
}>();

// Вычисляем начальную дату для календаря в зависимости от активного поля
const initialDate = computed(() => {
  return props.activeField === 'start' ? props.startDate : props.endDate;
});

// Вычисляем минимальную дату (сегодня или дата старта для конца)
const minDate = computed(() => {
  if (props.activeField === 'end' && props.startDate) {
    return props.startDate;
  }
  return new Date().toISOString().split('T')[0];
});

const onConfirm = (payload: { start: string }) => {
  if (props.activeField) {
    emit('confirm', props.activeField, payload.start);
  }
};
</script>

<style scoped>
/* Стили модального окна (перенесены из родителя) */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
  box-sizing: border-box;
}

.modal-content {
  background: var(--t-white, #FFFFFF);
  border-radius: 24px;
  padding: 24px;
  width: 100%;
  max-width: 360px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  animation: modal-slide-up 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  color: var(--t-black, #000000);
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  color: var(--t-gray-text, #9299A2);
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  color: var(--t-black, #000000);
}

/* Анимации */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

@keyframes modal-slide-up {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

/* Темная тема (базовая поддержка через CSS переменные, если они есть в :root) */
@media (prefers-color-scheme: dark) {
  .modal-content {
    background: var(--t-gray-bg, #1A1A1A);
  }
}
</style>