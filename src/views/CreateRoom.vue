<template>
  <div class="create-room-page">
    
    <!-- Хедер -->
    <header class="create-room-header">
      <button class="back-btn" @click="goBack" aria-label="Назад">
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M19 12H5M12 19l-7-7 7-7"/>
        </svg>
      </button>
      <h1 class="page-title">Создать комнату</h1>
      <div class="header-spacer"></div>
    </header>

    <!-- Основной контент -->
    <main class="create-room-content">
      
      <!-- Состояние: Форма создания -->
      <form v-if="!roomCreated" @submit.prevent="createRoom" class="room-form">
        
        <!-- Тема комнаты -->
        <div class="form-group">
          <label for="theme">🎯 Тема комнаты</label>
          <input
            id="theme"
            v-model="form.theme"
            type="text"
            placeholder="Например: Квартира на Ленина, Поездка в Сочи"
            required
            maxlength="100"
            class="t-input"
            :class="{ 'input-error': errors.theme }"
          />
          <span v-if="errors.theme" class="error-text">{{ errors.theme }}</span>
        </div>

        <!-- Описание (опционально) -->
        <div class="form-group optional">
          <label for="description">📝 Описание</label>
          <textarea
            id="description"
            v-model="form.description"
            placeholder="Детали, правила, примечания..."
            rows="3"
            maxlength="300"
            class="t-input t-input--textarea"
          />
          <span class="char-count">{{ form.description.length }}/300</span>
        </div>

        <!-- Количество участников -->
        <div class="form-group">
          <label for="maxParticipants">👥 Количество человек</label>
          <div class="input-with-stepper">
            <button 
              type="button" 
              class="stepper-btn" 
              @click="decrementParticipants"
              :disabled="form.maxParticipants <= 2"
              aria-label="Уменьшить"
            >−</button>
            <input
              id="maxParticipants"
              v-model.number="form.maxParticipants"
              type="number"
              min="2"
              max="50"
              required
              class="t-input stepper-input"
            />
            <button 
              type="button" 
              class="stepper-btn" 
              @click="incrementParticipants"
              :disabled="form.maxParticipants >= 50"
              aria-label="Увеличить"
            >+</button>
          </div>
          <span v-if="errors.maxParticipants" class="error-text">{{ errors.maxParticipants }}</span>
        </div>

        <!-- Тип доступа -->
        <div class="form-group">
          <label>🔐 Тип доступа</label>
          <div class="access-type-toggle">
            <button
              type="button"
              class="toggle-option"
              :class="{ active: form.isPrivate === false }"
              @click="form.isPrivate = false"
            >
              <span class="toggle-icon">🌐</span>
              <span class="toggle-label">Открытая</span>
              <span class="toggle-desc">Любой по ссылке</span>
            </button>
            <button
              type="button"
              class="toggle-option"
              :class="{ active: form.isPrivate === true }"
              @click="form.isPrivate = true"
            >
              <span class="toggle-icon">🔒</span>
              <span class="toggle-label">Закрытая</span>
              <span class="toggle-desc">Только по приглашению</span>
            </button>
          </div>
        </div>

        <!-- Валюта бюджета -->
        <div class="form-group">
          <label for="currency">💰 Валюта бюджета</label>
          <select id="currency" v-model="form.currency" class="t-input t-select">
            <option value="RUB">₽ Рубль</option>
            <option value="USD">$ Доллар</option>
            <option value="EUR">€ Евро</option>
            <option value="KZT">₸ Тенге</option>
            <option value="BYN">Br Бел. рубль</option>
          </select>
        </div>

        <!-- Лимит бюджета (опционально) -->
        <div class="form-group optional">
          <label for="budgetLimit">📊 Лимит бюджета</label>
          <div class="input-with-currency">
            <input
              id="budgetLimit"
              v-model.number="form.budgetLimit"
              type="number"
              min="0"
              step="100"
              placeholder="Не ограничен"
              class="t-input"
            />
            <span class="currency-badge">{{ form.currency }}</span>
          </div>
          <span class="helper-text">Оставьте 0, если лимит не нужен</span>
        </div>

        <!-- Период бюджета (опционально) -->
        <div class="period-selector">
        <button 
            type="button" 
            class="period-btn" 
            @click="openStartCalendar"
            :class="{ 'has-value': form.periodStart }"
        >
            <span class="period-icon">📅</span>
            <span class="period-text">
            {{ form.periodStart ? formatDate(form.periodStart) : 'Начало' }}
            </span>
        </button>
        
        <span class="period-separator">—</span>
        
        <button 
            type="button" 
            class="period-btn" 
            @click="openEndCalendar"
            :class="{ 'has-value': form.periodEnd }"
            :disabled="!form.periodStart"
        >
            <span class="period-icon">📅</span>
            <span class="period-text">
            {{ form.periodEnd ? formatDate(form.periodEnd) : 'Окончание' }}
            </span>
        </button>
        </div>

        <!-- Мини-календарь (вставить после period-selector): -->
        <MiniCalendar
            ref="calendarContainer"
            v-if="isCalendarOpen"
            :selected-date="selectedCalendarDate"
            :min-date="calendarMinDate"
            :is-open="isCalendarOpen"
            @select="handleDateSelect"
            @close="isCalendarOpen = false"
            class="mini-calendar-popup"
            />

        <!-- Кнопки -->
        <div class="form-actions">
          <button type="button" class="t-button t-button--secondary" @click="goBack">
            Отмена
          </button>
          <button 
            type="submit" 
            class="t-button t-button--primary" 
            :disabled="!isFormValid || isSubmitting"
          >
            {{ isSubmitting ? 'Создаю...' : '✨ Создать комнату' }}
          </button>
        </div>

      </form>

      <!-- Состояние: Комната создана (показываем ссылку) -->
      <div v-else class="room-created-state">
        <div class="success-icon">✅</div>
        <h2>Комната создана!</h2>
        <p class="room-theme">{{ createdRoom?.theme }}</p>
        
        <div class="invite-section">
          <label>🔗 Ссылка для присоединения</label>
          <div class="invite-link-wrapper">
            <input
              ref="linkInput"
              type="text"
              :value="inviteLink"
              readonly
              class="t-input invite-link"
            />
            <button 
              class="copy-btn" 
              @click="copyInviteLink"
              :class="{ copied: isCopied }"
              :title="isCopied ? 'Скопировано!' : 'Копировать'"
            >
              <span v-if="!isCopied">📋</span>
              <span v-else>✓</span>
            </button>
          </div>
          <p class="helper-text">
            {{ form.isPrivate 
              ? 'Отправьте ссылку только тем, кого хотите пригласить' 
              : 'Любой пользователь может присоединиться по этой ссылке' 
            }}
          </p>
        </div>

        <div class="created-room-actions">
          <button class="t-button t-button--secondary" @click="shareInvite">
            📤 Поделиться
          </button>
          <button class="t-button t-button--primary" @click="goToRoom">
            🚀 Перейти в комнату
          </button>
        </div>
      </div>

    </main>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import MiniCalendar from '../components/Calendar.vue';

// === Types ===
interface CreateRoomPayload {
  theme: string;
  description?: string;
  max_participants: number;
  is_private: boolean;
  currency: string;
  budget_limit?: number;
  period_start?: string;
  period_end?: string;
}

interface CreatedRoom {
  id: string;
  theme: string;
  invite_code: string;
}

// === Router & Global State ===
const router = useRouter();
const isSubmitting = ref(false);
const roomCreated = ref(false);
const createdRoom = ref<CreatedRoom | null>(null);
const isCopied = ref(false);
const linkInput = ref<HTMLInputElement | null>(null);
const errors = ref<Record<string, string>>({});

// === Form State (явная типизация полей) ===
const form = ref<{
  theme: string;
  description: string;
  maxParticipants: number;
  isPrivate: boolean;
  currency: string;
  budgetLimit: number;
  periodStart: string;  // не undefined!
  periodEnd: string;    // не undefined!
}>({
  theme: '',
  description: '',
  maxParticipants: 3,
  isPrivate: false,
  currency: 'RUB',
  budgetLimit: 0,
  periodStart: '',
  periodEnd: ''
});

// === Calendar State ===
const isCalendarOpen = ref(false);
const selectedCalendarDate = ref<Date | null>(null);
const calendarMode = ref<'start' | 'end'>('start');
const calendarContainer = ref<HTMLElement | null>(null);

// === Computed ===
const today = computed((): string => {
  const d = new Date();
  return d.toISOString().split('T')[0] || ''; // Гарантируем строку
});

const calendarMinDate = computed((): Date => {
  if (calendarMode.value === 'end' && form.value.periodStart) {
    return new Date(form.value.periodStart);
  }
  return new Date();
});

const isFormValid = computed((): boolean => {
  return (
    form.value.theme.trim().length >= 3 &&
    form.value.theme.trim().length <= 100 &&
    form.value.maxParticipants >= 2 &&
    form.value.maxParticipants <= 50
  );
});

const inviteLink = computed((): string => {
  if (!createdRoom.value?.invite_code) return '';
  const baseUrl = window.location.origin;
  return `${baseUrl}/join/${createdRoom.value.invite_code}` as string;
});

// === Helpers ===
const formatDate = (dateString: string): string => {
  // Защита от пустой строки
  if (!dateString) return '';
  const date = new Date(dateString);
  // Проверка на валидную дату
  if (isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  }).format(date);
};

// === Validation ===
const validateForm = (): boolean => {
  errors.value = {};

  if (!form.value.theme.trim()) {
    errors.value.theme = 'Тема обязательна';
  } else if (form.value.theme.trim().length < 3) {
    errors.value.theme = 'Минимум 3 символа';
  }

  if (form.value.maxParticipants < 2) {
    errors.value.maxParticipants = 'Минимум 2 участника';
  } else if (form.value.maxParticipants > 50) {
    errors.value.maxParticipants = 'Максимум 50 участников';
  }

  return Object.keys(errors.value).length === 0;
};

// === Calendar Handlers ===
const openStartCalendar = (): void => {
  calendarMode.value = 'start';
  selectedCalendarDate.value = form.value.periodStart
    ? new Date(form.value.periodStart)
    : new Date();
  isCalendarOpen.value = true;
};

const openEndCalendar = (): void => {
  if (!form.value.periodStart) return;
  calendarMode.value = 'end';
  selectedCalendarDate.value = form.value.periodEnd
    ? new Date(form.value.periodEnd)
    : new Date(form.value.periodStart);
  isCalendarOpen.value = true;
};

const handleDateSelect = (date: Date): void => {
  // toISOString() всегда возвращает строку, [0] тоже строка
  const dateString = date.toISOString().split('T')[0] ?? '';

  if (calendarMode.value === 'start') {
    form.value.periodStart = dateString;
    // Очищаем end, если он раньше нового start
    if (!form.value.periodEnd || form.value.periodEnd < dateString) {
      form.value.periodEnd = '';
    }
  } else {
    form.value.periodEnd = dateString;
  }
  isCalendarOpen.value = false;
};

// === Click Outside Handler (native) ===
const handleOutsideClick = (e: MouseEvent): void => {
  const target = e.target as HTMLElement;
  if (
    !target.closest('.mini-calendar-popup') &&
    !target.closest('.period-btn')
  ) {
    isCalendarOpen.value = false;
  }
};

// === Form Actions ===
const goBack = (): void => router.back();

const incrementParticipants = (): void => {
  if (form.value.maxParticipants < 50) form.value.maxParticipants++;
};

const decrementParticipants = (): void => {
  if (form.value.maxParticipants > 2) form.value.maxParticipants--;
};

const createRoom = async (): Promise<void> => {
  if (!validateForm()) return;
  isSubmitting.value = true;

  try {
    // Собираем payload с проверками на пустые строки
    const payload: CreateRoomPayload = {
      theme: form.value.theme.trim(),
      ...(form.value.description.trim() && { description: form.value.description.trim() }),
      max_participants: form.value.maxParticipants,
      is_private: form.value.isPrivate,
      currency: form.value.currency,
      ...(form.value.budgetLimit > 0 && { budget_limit: form.value.budgetLimit }),
      // ✅ Явно проверяем на непустую строку перед добавлением
      ...(form.value.periodStart && { period_start: form.value.periodStart }),
      ...(form.value.periodEnd && { period_end: form.value.periodEnd })
    };

    const response = await fetch('/api/rooms', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Ошибка создания комнаты');
    }

    createdRoom.value = await response.json();
    roomCreated.value = true;
    setTimeout(copyInviteLink, 500);
    
  } catch (error: any) {
    console.error('Failed to create room:', error);
    alert(error.message || 'Не удалось создать комнату. Попробуйте ещё раз.');
  } finally {
    isSubmitting.value = false;
  }
};

const copyInviteLink = async (): Promise<void> => {
  try {
    await navigator.clipboard.writeText(inviteLink.value);
    isCopied.value = true;
    setTimeout(() => (isCopied.value = false), 2000);
  } catch {
    if (linkInput.value) {
      linkInput.value.select();
      document.execCommand('copy');
      isCopied.value = true;
      setTimeout(() => (isCopied.value = false), 2000);
    }
  }
};

const shareInvite = async (): Promise<void> => {
  if (navigator.share) {
    try {
      await navigator.share({
        title: 'Присоединяйтесь к комнате',
        text: `Комната "${createdRoom.value?.theme}"`,
        url: inviteLink.value
      });
    } catch {
      copyInviteLink();
    }
  } else {
    copyInviteLink();
  }
};

const goToRoom = (): void => {
  if (createdRoom.value) {
    router.push(`/rooms/${createdRoom.value.id}`);
  }
};

// === Lifecycle ===
onMounted(() => {
  form.value.periodStart = today.value;
  document.addEventListener('click', handleOutsideClick);
});

onUnmounted(() => {
  document.removeEventListener('click', handleOutsideClick);
});
</script>

<style scoped>
/* === Подключение референсных токенов === */
* {
  box-sizing: border-box;
}

:root {
  /* Основные цвета T-Bank */
  --t-yellow: #FFDD2D;
  --t-black: #000000;
  --t-white: #FFFFFF;
  --t-gray-bg: #F6F7F8;
  --t-gray-text: #9299A2;
  --t-dark-gray: #333333;
  --t-font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* === Базовые настройки страницы === */
.create-room-page {
  min-height: 100vh;
  background: var(--t-white);
  font-family: var(--t-font-family);
  color: var(--t-black);
  display: flex;
  flex-direction: column;
  -webkit-font-smoothing: antialiased;
}

/* === Хедер === */
.create-room-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.25rem;
  background: var(--t-white);
  border-bottom: 1px solid #E2E8F0;
  position: sticky;
  top: 0;
  z-index: 10;
}

.back-btn {
  background: none;
  border: none;
  padding: 0.5rem;
  cursor: pointer;
  border-radius: 12px;
  color: var(--t-black);
  display: flex;
  align-items: center;
  transition: background-color 0.2s ease;
}
.back-btn:hover { 
  background: var(--t-gray-bg); 
}
.back-btn .icon { 
  width: 24px; 
  height: 24px; 
}

.page-title {
  flex: 1;
  margin: 0;
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  text-align: center;
  padding-right: 2rem;
  color: var(--t-black);
}
.header-spacer { 
  width: 40px; 
}

/* === Контент === */
.create-room-content {
  flex: 1;
  padding: 1.5rem;
  max-width: 520px;
  margin: 0 auto;
  width: 100%;
}

/* === Форма (карточка в стиле T-Bank) === */
.room-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  background: var(--t-gray-bg);
  border-radius: 20px;
  padding: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.form-group.optional label::after {
  content: ' (необязательно)';
  font-weight: 400;
  color: var(--t-gray-text);
  font-size: 0.9em;
}

label {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--t-dark-gray);
  letter-spacing: -0.01em;
}

/* Поля ввода в стиле T-Bank */
.t-input {
  padding: 0.875rem 1rem;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  font-size: 1rem;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
  background: var(--t-white);
  color: var(--t-black);
  font-family: var(--t-font-family);
}
.t-input:focus {
  outline: none;
  border-color: var(--t-yellow);
  box-shadow: 0 0 0 3px rgba(255, 221, 45, 0.2);
}
.t-input.input-error {
  border-color: #EF4444;
}
.t-input--textarea {
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}
.char-count {
  text-align: right;
  font-size: 0.75rem;
  color: var(--t-gray-text);
}
.error-text {
  font-size: 0.8rem;
  color: #EF4444;
}
.helper-text {
  font-size: 0.8rem;
  color: var(--t-gray-text);
}

/* Stepper для количества участников */
.input-with-stepper {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.stepper-btn {
  width: 40px;
  height: 44px;
  border: 1px solid #E2E8F0;
  background: var(--t-white);
  border-radius: 12px;
  font-size: 1.25rem;
  cursor: pointer;
  transition: all 0.2s ease;
  color: var(--t-black);
  font-weight: 500;
}
.stepper-btn:hover:not(:disabled) {
  background: var(--t-gray-bg);
  border-color: var(--t-yellow);
}
.stepper-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}
.stepper-input {
  flex: 1;
  text-align: center;
  -moz-appearance: textfield;
}
.stepper-input::-webkit-outer-spin-button,
.stepper-input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

/* Toggle для типа доступа */
.access-type-toggle {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}
.toggle-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem;
  border: 2px solid #E2E8F0;
  border-radius: 12px;
  background: var(--t-white);
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: center;
}
.toggle-option:hover {
  border-color: var(--t-yellow);
}
.toggle-option.active {
  border-color: var(--t-yellow);
  background: rgba(255, 221, 45, 0.1);
}
.toggle-icon { 
  font-size: 1.5rem; 
}
.toggle-label { 
  font-weight: 600; 
  color: var(--t-black); 
  letter-spacing: -0.01em;
}
.toggle-desc { 
  font-size: 0.75rem; 
  color: var(--t-gray-text); 
}

/* Select */
.t-select {
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%239299A2' stroke-width='2'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 1rem center;
  padding-right: 2.5rem;
  cursor: pointer;
}

/* Input с валютой */
.input-with-currency {
  position: relative;
}
.currency-badge {
  position: absolute;
  right: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--t-gray-text);
  font-weight: 600;
  pointer-events: none;
}

/* Период (даты) */
.period-inputs {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.period-separator { 
  color: var(--t-gray-text); 
}

/* === Кнопки в стиле T-Bank === */
.form-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}
.t-button {
  flex: 1;
  padding: 12px 24px;
  border: none;
  border-radius: 12px;
  font-weight: 600;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.4s ease, transform 0.4s ease;
  font-family: var(--t-font-family);
}
.t-button--secondary {
  background: var(--t-gray-bg);
  color: var(--t-black);
}
.t-button--secondary:hover { 
  background: #E8EAED; 
}
.t-button--primary {
  background: var(--t-yellow);
  color: var(--t-black);
}
.t-button--primary:hover:not(:disabled) {
  background: #F7D000;
  transform: scale(1.02);
}
.t-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

/* === Состояние: Комната создана === */
.room-created-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 2rem 1rem;
  gap: 1.5rem;
  background: var(--t-gray-bg);
  border-radius: 20px;
}
.success-icon {
  font-size: 3rem;
  animation: popIn 0.3s ease;
}
@keyframes popIn {
  0% { transform: scale(0); }
  70% { transform: scale(1.2); }
  100% { transform: scale(1); }
}
.room-created-state h2 {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--t-black);
}
.room-theme {
  margin: 0;
  font-size: 1.1rem;
  color: var(--t-gray-text);
  font-weight: 500;
}

/* Ссылка для приглашения */
.invite-section {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.invite-section label {
  text-align: left;
  font-weight: 600;
  color: var(--t-dark-gray);
}
.invite-link-wrapper {
  display: flex;
  gap: 0.5rem;
}
.invite-link {
  flex: 1;
  font-family: monospace;
  font-size: 0.9rem;
  background: var(--t-white);
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  padding: 0.875rem 1rem;
  color: var(--t-black);
}
.copy-btn {
  padding: 0 1rem;
  border: 1px solid #E2E8F0;
  background: var(--t-white);
  border-radius: 12px;
  font-size: 1.2rem;
  cursor: pointer;
  transition: all 0.2s ease;
}
.copy-btn:hover {
  background: var(--t-gray-bg);
  border-color: var(--t-yellow);
}
.copy-btn.copied {
  background: var(--t-yellow);
  border-color: var(--t-yellow);
  color: var(--t-black);
}

/* Кнопки действий после создания */
.created-room-actions {
  display: flex;
  gap: 0.75rem;
  width: 100%;
  margin-top: 1rem;
}

/* === Адаптив === */
@media (max-width: 480px) {
  .create-room-content { 
    padding: 1rem; 
  }
  .access-type-toggle { 
    grid-template-columns: 1fr; 
  }
  .form-actions, 
  .created-room-actions { 
    flex-direction: column; 
  }
  .invite-link-wrapper { 
    flex-direction: column; 
  }
  .copy-btn { 
    padding: 0.875rem; 
  }
}

/* === Селектор периода (кнопки вместо input date) === */
.period-selector {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  position: relative; /* для позиционирования всплывающего календаря */
}

.period-btn {
  flex: 1;
  min-width: 140px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.875rem 1rem;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  background: var(--t-white, #FFFFFF);
  color: var(--t-black, #000000);
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: var(--t-font-family, 'Inter', sans-serif);
  text-align: left;
}

.period-btn:hover:not(:disabled) {
  border-color: var(--t-yellow, #FFDD2D);
  background: rgba(255, 221, 45, 0.05);
}

.period-btn.has-value {
  border-color: var(--t-yellow, #FFDD2D);
  background: rgba(255, 221, 45, 0.08);
}

.period-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.period-icon {
  font-size: 1.1rem;
  flex-shrink: 0;
}

.period-text {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.period-separator {
  color: var(--t-gray-text, #9299A2);
  font-weight: 500;
  user-select: none;
}

/* === Всплывающий календарь === */
.mini-calendar-popup {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  z-index: 50;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

/* Чтобы календарь не обрезался внутри формы */
.room-form {
  position: relative;
  overflow: visible;
}

/* === Адаптив для календаря === */
@media (max-width: 480px) {
  .period-selector {
    flex-direction: column;
    align-items: stretch;
  }
  .period-separator {
    align-self: center;
    margin: -0.25rem 0;
  }
  .mini-calendar-popup {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    top: auto;
    border-radius: 20px 20px 0 0;
    max-width: 100%;
    z-index: 100;
  }
}

/* === Темная тема (под референс) === */
@media (prefers-color-scheme: dark) {
  :root {
    --t-white: #000000;
    --t-gray-bg: #1A1A1A;
    --t-black: #FFFFFF;
    --t-dark-gray: #ECECEC;
    --t-gray-text: #828282;
    --t-yellow: #FFDD2D;
  }

  .create-room-page {
    background-color: var(--t-white);
    color: var(--t-black);
  }

  .room-form,
  .room-created-state {
    border: 1px solid #2C2C2C;
  }

  .t-input,
  .stepper-btn,
  .toggle-option,
  .invite-link,
  .copy-btn {
    background: var(--t-white);
    border-color: #2C2C2C;
    color: var(--t-black);
  }

  .t-input:focus {
    border-color: var(--t-yellow);
    box-shadow: 0 0 0 3px rgba(255, 221, 45, 0.3);
  }

  .back-btn:hover,
  .stepper-btn:hover:not(:disabled),
  .copy-btn:hover {
    background: #2C2C2C;
  }

  .t-button--secondary {
    background: #2C2C2C;
    color: var(--t-black);
  }
  .t-button--secondary:hover {
    background: #3A3A3A;
  }
}
</style>