<template>
  <Teleport to="body">
    <div v-if="modelValue" class="modal-overlay" @click="handleOverlayClick">
      <div class="modal-content" @click.stop>
        
        <div class="modal-header">
          <h3>{{ title }}</h3>
          <button class="modal-close" @click="close" aria-label="Закрыть">✕</button>
        </div>

        <form @submit.prevent="submitForm" class="contribution-form">
          
          <!-- 1. КТО ОПЛАТИЛ (Радио-кнопки с аватарами) -->
          <div class="form-section">
            <label class="section-label">💳 Кто оплатил?</label>
            <div class="users-grid">
              <div 
                v-for="user in participants" 
                :key="user.id"
                class="user-card"
                :class="{ selected: form.payerId === user.id }"
                @click="form.payerId = user.id"
              >
                <div class="user-avatar-small">
                  {{ getInitials(user.name) }}
                </div>
                <span class="user-name">{{ user.name }}</span>
                <div class="check-icon" v-if="form.payerId === user.id">✓</div>
              </div>
            </div>
          </div>

          <!-- 2. ЗА КОГО (Чекбоксы с аватарами) -->
          <div class="form-section">
            <div class="section-label-row">
              <label class="section-label">👥 За кого вносим?</label>
              <button type="button" class="select-all-btn" @click="selectAll">
                {{ isAllSelected ? 'Снять все' : 'Выбрать всех' }}
              </button>
            </div>
            
            <!-- Горизонтальный скролл вместо вертикального списка -->
            <div class="users-list-horizontal">
              <div 
                v-for="user in participants" 
                :key="user.id"
                class="user-chip"
                :class="{ selected: form.beneficiaryIds.includes(user.id) }"
                @click="toggleBeneficiary(user.id)"
              >
                <div class="user-avatar-tiny">
                  {{ getInitials(user.name) }}
                </div>
                <span class="user-name-chip">{{ user.name }}</span>
                <div class="chip-check" v-if="form.beneficiaryIds.includes(user.id)">✓</div>
              </div>
            </div>
            <span v-if="form.beneficiaryIds.length === 0 && form.payerId" class="error-text">
              Выберите хотя бы одного получателя
            </span>
          </div>

          <!-- 3. КАТЕГОРИЯ И СУММА (Оставляем как было, но можно сгруппировать) -->
          <div class="form-row">
            <div class="form-group flex-grow">
              <label>На что?</label>
              <input v-model="form.category" type="text" placeholder="Продукты, ЖКХ..." required class="t-input" />
            </div>
            <div class="form-group" style="width: 120px;">
              <label>Сумма</label>
              <div class="input-with-currency">
                <input v-model.number="form.amount" type="number" min="0.01" step="0.01" required class="t-input" />
                <span class="currency-badge">{{ currency }}</span>
              </div>
            </div>
          </div>

          <!-- Комментарий -->
          <div class="form-group">
            <label>Комментарий</label>
            <textarea v-model="form.comment" rows="2" class="t-input t-input--textarea" placeholder="Детали..."></textarea>
          </div>

          <!-- Кнопки -->
          <div class="form-actions">
            <button type="button" class="t-button t-button--secondary" @click="close">Отмена</button>
            <button type="submit" class="t-button t-button--primary" :disabled="!isFormValid || isSubmitting">
              {{ isSubmitting ? 'Сохраняем...' : 'Добавить в бюджет' }}
            </button>
          </div>

        </form>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';

// === Props ===
const props = defineProps<{
  modelValue: boolean;
  title?: string;
  currency?: string;
  roomId: string;
  participants: Array<{ id: string; name: string }>;
}>();

// === Emits ===
const emit = defineEmits<{
  'update:modelValue': [value: boolean];
  'submitted': [data: ContributionPayload];
  'closed': [];
}>();

// === Types ===
interface ContributionPayload {
  room_id: string;
  category: string;
  amount: number;
  payer_id: string;
  beneficiary_ids: string[];
  comment?: string;
}

interface FormData {
  category: string;
  amount: number | null;
  comment: string;
  payerId: string;
  beneficiaryIds: string[];
}

// === State ===
const form = ref<FormData>({
  category: '',
  amount: null,
  comment: '',
  payerId: '',
  beneficiaryIds: []
});

const isSubmitting = ref(false);
const allParticipantIds = computed(() => props.participants.map(p => p.id));
const isAllSelected = computed(() => {
  // Если участников нет, считаем что "все выбраны" (кнопка будет "Снять все", но массив пуст)
  if (allParticipantIds.value.length === 0) return false;
  
  // Проверяем, что длина совпадает И каждый ID из списка участников есть в выбранных
  return form.value.beneficiaryIds.length === allParticipantIds.value.length &&
         allParticipantIds.value.every(id => form.value.beneficiaryIds.includes(id));
});

// Внутри script setup модалки
const getInitials = (name: string) => {
  if (!name) return '?';
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
};

// === Computed ===
const isFormValid = computed(() => {
  const hasCategory = form.value.category.trim().length > 0;
  const hasAmount = form.value.amount !== null && form.value.amount > 0;
  const hasPayer = !!form.value.payerId;
  const hasBeneficiaries = form.value.beneficiaryIds.length > 0;

  return hasCategory && hasAmount && hasPayer && hasBeneficiaries;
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
  if (e.target === e.currentTarget) {
    close();
  }
};

const resetForm = () => {
  form.value = {
    category: '',
    amount: null,
    comment: '',
    payerId: '',
    beneficiaryIds: []
  };
  isSubmitting.value = false;
};

const toggleBeneficiary = (userId: string) => {
  const index = form.value.beneficiaryIds.indexOf(userId);
  if (index === -1) {
    form.value.beneficiaryIds.push(userId);
  } else {
    form.value.beneficiaryIds.splice(index, 1);
  }
};


const selectAll = () => {
  const allIds = props.participants.map(p => p.id);
  
  // Переключаем состояние: если выбраны все, то сбрасываем, иначе выбираем всех
  if (form.value.beneficiaryIds.length === allIds.length) {
    form.value.beneficiaryIds = [];
  } else {
    form.value.beneficiaryIds = [...allIds];
  }
};

const submitForm = async () => {
  if (!isFormValid.value) return;
  
  isSubmitting.value = true;
  
  try {
    const payload: ContributionPayload = {
      room_id: props.roomId,
      category: form.value.category.trim(),
      amount: form.value.amount!,
      payer_id: form.value.payerId,
      beneficiary_ids: form.value.beneficiaryIds,
      ...(form.value.comment.trim() && { comment: form.value.comment.trim() })
    };
    
    // TODO: Вызов API
    // await api.post(`/api/rooms/${props.roomId}/budget/contributions`, payload);
    
    emit('submitted', payload);
    close();
    
  } catch (error) {
    console.error('Failed to add contribution:', error);
    // Опционально: emit('error', error);
  } finally {
    isSubmitting.value = false;
  }
};

// Сброс формы при повторном открытии (если нужно)
watch(() => props.modelValue, (newVal) => {
  if (newVal) {
    // Можно предустановить плательщика как текущего пользователя, если есть такая логика
    // form.value.payerId = currentUser.id; 
  }
});

</script>
<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* === Базовые настройки модалки === */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6); /* Чуть темнее для контраста */
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease, transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
}

.modal-content {
  background: var(--t-gray-bg, #F6F7F8);
  border-radius: 24px;
  width: 100%;
  max-width: 480px;
  box-shadow: 0 20px 40px rgba(0,0,0,0.12);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  max-height: 90vh;
}

@media (prefers-color-scheme: dark) {
  .modal-content {
    background: #1A1A1A;
    border: 1px solid #2C2C2C;
  }
}

/* === Хедер === */
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 32px;
  background: transparent;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--t-black, #000000);
  letter-spacing: -0.02em;
}

@media (prefers-color-scheme: dark) {
  .modal-header h3 {
    color: #FFFFFF;
  }
}

.modal-close {
  background: transparent;
  border: none;
  padding: 8px;
  cursor: pointer;
  color: var(--t-gray-text, #9299A2);
  border-radius: 12px;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-close:hover {
  background: rgba(0,0,0,0.05);
  color: var(--t-black, #000000);
}

@media (prefers-color-scheme: dark) {
  .modal-close:hover {
    background: rgba(255,255,255,0.1);
    color: #FFFFFF;
  }
}

/* === Форма === */
.contribution-form {
  padding: 0 32px 32px 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  overflow-y: auto;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.section-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--t-dark-gray, #333333);
  letter-spacing: -0.01em;
}

.section-label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* Добавить/заменить в style scoped */

/* === Горизонтальный список получателей === */
.users-list-horizontal {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding: 4px 4px 8px;
  scroll-snap-type: x mandatory;
  -webkit-overflow-scrolling: touch;
}

.users-list-horizontal::-webkit-scrollbar {
  height: 4px;
}

.users-list-horizontal::-webkit-scrollbar-track {
  background: transparent;
}

.users-list-horizontal::-webkit-scrollbar-thumb {
  background: #CBD5E1;
  border-radius: 4px;
}

@media (prefers-color-scheme: dark) {
  .users-list-horizontal::-webkit-scrollbar-thumb {
    background: #555;
  }
}

.user-chip {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px 12px;
  background: var(--t-white, #FFFFFF);
  border: 2px solid transparent;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  scroll-snap-align: start;
  flex-shrink: 0;
  width: 72px;
  position: relative;
  box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}

.user-chip:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(0,0,0,0.08);
}

.user-chip.selected {
  border-color: var(--t-black, #000000);
  background: #fff;
}

.user-avatar-tiny {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #E2E8F0;
  color: #475569;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  margin-bottom: 6px;
  flex-shrink: 0;
}

.user-name-chip {
  font-size: 0.75rem;
  font-weight: 500;
  text-align: center;
  color: var(--t-black, #000000);
  line-height: 1.2;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  width: 100%;
}

.chip-check {
  position: absolute;
  top: 4px;
  right: 4px;
  background: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  border-radius: 50%;
  width: 16px;
  height: 16px;
  font-size: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.select-all-btn {
  background: none;
  border: none;
  color: var(--t-black, #000000);
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 3px;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.2s;
}

.select-all-btn:hover {
  background: rgba(0,0,0,0.05);
}

@media (prefers-color-scheme: dark) {
  .section-label, .select-all-btn {
    color: #FFFFFF;
  }
  .select-all-btn:hover {
    background: rgba(255,255,255,0.1);
  }
}

/* === Сетка пользователей (Кто оплатил) === */
.users-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(90px, 1fr));
  gap: 12px;
}

.user-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px;
  background: var(--t-white, #FFFFFF);
  border: 2px solid transparent;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.user-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.user-card.selected {
  border-color: var(--t-black, #000000);
  background: #fff;
  transition: all 0.2s;
}

.user-avatar-small {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #E2E8F0;
  color: #475569;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 8px;
  flex-shrink: 0;
}

.user-name {
  font-size: 0.8rem;
  font-weight: 500;
  text-align: center;
  color: var(--t-black, #000000);
  line-height: 1.2;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

@media (prefers-color-scheme: dark) {
  .user-name {
    color: #FFFFFF;
  }
  .user-avatar-small {
    background: #3E3E3E;
    color: #CCCCCC;
  }
}

.check-icon {
  position: absolute;
  top: 6px;
  right: 6px;
  background: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  border-radius: 50%;
  width: 20px;
  height: 20px;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

@media (prefers-color-scheme: dark) {
  .users-list-scrollable {
    background: #2C2C2C;
    border-color: #3E3E3E;
  }
}

.user-row.selected {
  background: rgba(255, 221, 45, 0.15); /* Желтоватый фон при выборе */
}


.error-text {
  font-size: 0.8rem;
  color: #FF3B30;
  font-weight: 500;
  margin-top: 4px;
  display: block;
}

/* === Поля ввода (Группировка) === */
.form-row {
  display: flex;
  gap: 16px;
}

.flex-grow {
  flex-grow: 1;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--t-dark-gray, #333333);
}


.t-input {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  font-size: 1rem;
  font-family: inherit;
  color: var(--t-black, #000000);
  background-color: var(--t-white, #FFFFFF);
  transition: all 0.2s ease;
  outline: none;
  box-sizing: border-box;
  font-weight: 500;
}

.t-input::placeholder {
  color: var(--t-gray-text, #9299A2);
}

.t-input:focus {
  border-color: var(--t-black, #000000);
  box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.08);
}

.user-card.selected .user-name,
.user-chip.selected .user-name-chip {
  color: #FFFFFF;
}

.input-with-currency {
  position: relative;
}

.currency-badge {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--t-gray-text, #9299A2);
  font-weight: 600;
  pointer-events: none;
  font-size: 0.9rem;
}

.t-input--textarea {
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}

/* === Кнопки действий === */
.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 8px;
}

.t-button {
  flex: 1;
  padding: 16px;
  border: none;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: transform 0.2s ease, background-color 0.2s;
  letter-spacing: -0.01em;
}

.t-button--secondary {
  background: transparent;
  color: var(--t-black, #000000);
  border: 1px solid #E2E8F0;
}

.t-button--secondary:hover {
  background: rgba(0,0,0,0.05);
}

.t-button--primary {
  background-color: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  box-shadow: 0 4px 12px rgba(255, 221, 45, 0.3);
}

.t-button--primary:hover:not(:disabled) {
  transform: scale(1.02);
  background-color: #F7D000;
}

.t-button--primary:active:not(:disabled) {
  transform: scale(0.98);
}

.t-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
  background-color: #E2E8F0;
  color: #9299A2;
  box-shadow: none;
}
</style>