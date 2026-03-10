<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="modelValue" class="modal-overlay" @click="handleOverlayClick">
        <div class="modal-content" @click.stop>
          
          <!-- Хедер модалки -->
          <div class="modal-header">
            <h3>{{ title }}</h3>
            <button class="modal-close" @click="close" aria-label="Закрыть">
              <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6L6 18M6 6l12 12"/>
              </svg>
            </button>
          </div>

          <!-- Форма добавления вклада -->
          <form @submit.prevent="submitForm" class="contribution-form">
            
            <!-- Категория (ключ) -->
            <div class="form-group">
              <label for="category">На что вносите?</label>
              <input
                id="category"
                v-model="form.category"
                type="text"
                placeholder="Например: Интернет, Продукты, ЖКХ"
                required
                maxlength="50"
                class="t-input"
              />
            </div>

            <!-- Сумма (значение) -->
            <div class="form-group">
              <label for="amount">Сумма</label>
              <div class="input-with-currency">
                <input
                  id="amount"
                  v-model.number="form.amount"
                  type="number"
                  min="1"
                  step="0.01"
                  placeholder="0.00"
                  required
                  class="t-input"
                />
                <span class="currency-badge">{{ currency }}</span>
              </div>
            </div>

            <!-- Комментарий (опционально) -->
            <div class="form-group optional">
              <label for="comment">Комментарий</label>
              <textarea
                id="comment"
                v-model="form.comment"
                placeholder="Детали (необязательно)"
                rows="3"
                class="t-input t-input--textarea"
              />
            </div>

            <!-- Кнопки -->
            <div class="form-actions">
              <button type="button" class="t-button t-button--secondary" @click="close">
                Отмена
              </button>
              <button 
                type="submit" 
                class="t-button t-button--primary" 
                :disabled="!isFormValid || isSubmitting"
              >
                {{ isSubmitting ? 'Добавляю...' : 'Добавить в бюджет' }}
              </button>
            </div>

          </form>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';

// === Props ===
const props = defineProps<{
  modelValue: boolean;           // v-model:isOpen
  title?: string;                // Заголовок модалки
  currency?: string;             // Валюта (RUB, USD...)
  roomId: string;                // ID комнаты для отправки на бэкенд
}>();

// === Emits ===
const emit = defineEmits<{
  'update:modelValue': [value: boolean];  // Для v-model
  'submitted': [data: ContributionPayload]; // Успешная отправка
  'closed': [];                            // Просто закрыли
}>();

// === Types ===
interface ContributionPayload {
  room_id: string;
  category: string;      // "ключ" - на что тратим
  amount: number;        // "значение" - сумма
  comment?: string;      // опционально
  participant_id?: string; // можно добавить позже
}

// === State ===
const form = ref({
  category: '',
  amount: null as number | null,
  comment: ''
});
const isSubmitting = ref(false);

// === Computed ===
const isFormValid = computed(() => {
  return form.value.category.trim().length > 0 
    && form.value.amount !== null 
    && form.value.amount! > 0;
});

const title = computed(() => props.title || 'Добавить вклад');
const currency = computed(() => props.currency || 'RUB');

// === Methods ===
const close = () => {
  emit('update:modelValue', false);
  emit('closed');
  resetForm();
};

const handleOverlayClick = (e: MouseEvent) => {
  // Закрываем только при клике на оверлей, не на контент
  if (e.target === e.currentTarget) {
    close();
  }
};

const resetForm = () => {
  form.value = { category: '', amount: null, comment: '' };
  isSubmitting.value = false;
};

const submitForm = async () => {
  if (!isFormValid.value) return;
  
  isSubmitting.value = true;
  
  try {
    const payload: ContributionPayload = {
      room_id: props.roomId,
      category: form.value.category.trim(),
      amount: form.value.amount!,
      ...(form.value.comment.trim() && { comment: form.value.comment.trim() })
    };
    
    // 🔄 Здесь будет вызов API:
    // await api.post('/api/rooms/{room_id}/budget/contributions', payload);
    
    // Эмитим данные родителю (для обновления круга)
    emit('submitted', payload);
    
    close(); // Закрываем модалку после успеха
    
  } catch (error) {
    console.error('Failed to add contribution:', error);
    // Можно добавить emit('error', error) для обработки в родителе
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<style scoped>
/* === Overlay & Animation === */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-content {
  background: var(--bg-card, #fff);
  border-radius: 16px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 20px 40px rgba(0,0,0,0.15);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

/* === Header === */
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.25rem;
  border-bottom: 1px solid var(--border, #eee);
}
.modal-header h3 {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
}
.modal-close {
  background: none;
  border: none;
  padding: 0.25rem;
  cursor: pointer;
  color: var(--text-secondary, #666);
  border-radius: 8px;
}
.modal-close:hover {
  background: var(--hover, #f5f5f5);
  color: var(--text, #000);
}

/* === Form === */
.contribution-form {
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.form-group.optional label::after {
  content: ' (необязательно)';
  font-weight: 400;
  color: var(--text-secondary, #666);
  font-size: 0.9em;
}
label {
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text, #000);
}
.t-input {
  padding: 0.75rem 1rem;
  border: 1px solid var(--border, #ddd);
  border-radius: 10px;
  font-size: 1rem;
  transition: border-color 0.2s;
}
.t-input:focus {
  outline: none;
  border-color: var(--primary, #3b82f6);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}
.input-with-currency {
  position: relative;
}
.currency-badge {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-secondary, #666);
  font-weight: 500;
  pointer-events: none;
}
.t-input--textarea {
  resize: vertical;
  min-height: 80px;
}

/* === Actions === */
.form-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}
.t-button {
  flex: 1;
  padding: 0.75rem 1rem;
  border: none;
  border-radius: 10px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}
.t-button--secondary {
  background: var(--bg-secondary, #f5f5f5);
  color: var(--text, #000);
}
.t-button--secondary:hover {
  background: var(--hover, #e5e5e5);
}
.t-button--primary {
  background: var(--primary, #3b82f6);
  color: white;
}
.t-button--primary:hover:not(:disabled) {
  background: var(--primary-dark, #2563eb);
}
.t-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* === Mobile === */
@media (max-width: 480px) {
  .modal-content {
    max-width: 100%;
    margin: 0.5rem;
  }
  .form-actions {
    flex-direction: column-reverse;
  }
}
</style>