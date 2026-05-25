<template>
  <div class="page">
    <header class="header">
      <button class="icon-btn" @click="goBack">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
      <h1>Новая комната</h1>
      <div class="spacer"></div>
    </header>

    <main class="content">
      <form v-if="!success" @submit.prevent="submit" class="t-card stacking">
        
        <div class="field all_width">
          <label>Тема</label>
          <input v-model="f.theme" required placeholder="Например: Отпуск" class="inp bordering">
        </div>

        <div class="field all_width">
          <label>Описание</label>
          <textarea v-model="f.desc" rows="2" placeholder="Детали..." class="inp bordering"></textarea>
        </div>

        <div class="row all_width">
          <div class="field flex-1">
            <label>Участников</label>
            <div class="stepper bordering">
              <button type="button" @click="f.people > 2 && f.people--" class="s-btn">−</button>
              <input v-model.number="f.people" type="number" min="2" max="50" class="inp center" readonly>
              <button type="button" @click="f.people < 50 && f.people++" class="s-btn">+</button>
            </div>
          </div>
          <div class="field flex-1">
            <label>Валюта</label>
            <select v-model="f.cur" class="inp bordering">
              <option>RUB</option><option>USD</option><option>EUR</option>
            </select>
          </div>
        </div>

        <div class="field all_width">
          <label>Доступ</label>
          <div class="toggle">
            <button type="button" :class="{on: !f.private}" @click="f.private=false" class="t-opt bordering">🌐 Открытый</button>
            <button type="button" :class="{on: f.private}" @click="f.private=true" class="t-opt bordering">🔒 Закрытый</button>
          </div>
        </div>

        <!-- Блок дат с триггерами для модального окна -->
        <div class="row dates-row all_width">
          <div class="field flex-1">
            <label>Старт</label>
            <input 
              type="text" 
              :value="formatDate(f.start)" 
              placeholder="ДД.ММ.ГГГГ" 
              readonly 
              @click="openCalendar('start')"
              class="inp bordering date-trigger"
            >
          </div>
          <div class="field flex-1">
            <label>Финиш</label>
            <input 
              type="text" 
              :value="formatDate(f.end)" 
              placeholder="ДД.ММ.ГГГГ" 
              readonly 
              @click="openCalendar('end')"
              :disabled="!f.start"
              class="inp bordering date-trigger"
              :class="{ disabled: !f.start }"
            >
          </div>
        </div>

        <button type="submit" :disabled="loading" class="t-button all_width to_center">
          {{ loading ? '...' : 'Создать' }}
        </button>
      </form>

      <div v-else class="t-card stacking success">
        <div class="emoji">🎉</div>
        <h2>Готово!</h2>
        <p>{{ f.theme }}</p>
        
        <div class="link-box all_width">
          <input :value="link" readonly class="inp bordering mono">
          <button @click="copy" class="btn icon t-button">{{ copied ? '✓' : '📋' }}</button>
        </div>

        <div class="actions all_width">
          <button @click="share" class="t-button sec">Поделиться</button>
          <button @click="goToRoom" class="t-button pri">Перейти</button>
        </div>
      </div>
    </main>

    <!-- Модальное окно календаря -->
    <CalendarModal 
      v-model="isCalendarOpen"
      :active-field="activeField"
      :start-date="f.start"
      :end-date="f.end"
      @confirm="onDateConfirm"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue';
import { useRouter } from 'vue-router';
import CalendarModal from '../components/create_room/CalendarModal.vue';
import { API_URL } from '../utils/ip_get';

const router = useRouter();

const loading = ref(false);
const success = ref(false);
const copied = ref(false);

const roomId = ref<number | null>(null);
const inviteCode = ref<string | null>(null);   // ← новое

// Состояние модального окна
const isCalendarOpen = ref(false);
const activeField = ref<'start' | 'end' | null>(null);

const f = reactive({
  theme: '', 
  desc: '', 
  people: 3, 
  private: false, 
  cur: 'RUB', 
  start: '', 
  end: ''    
});

const link = computed(() => {
  return inviteCode.value 
    ? `${location.origin}/join/${inviteCode.value}` 
    : '';
});

const onDateConfirm = (field: 'start' | 'end', date: string) => {
  f[field] = date;
  if (field === 'start' && f.end && f.end < f.start) {
    f.end = '';
  }
  isCalendarOpen.value = false;
  activeField.value = null;
};

const goBack = () => router.back();
const goToRoom = () => router.push(`/room/${roomId.value}`);

const formatDate = (dateStr: string) => {
  if (!dateStr) return '';
  const [y, m, d] = dateStr.split('-');
  return `${d}.${m}.${y}`;
};

const openCalendar = (field: 'start' | 'end') => {
  activeField.value = field;
  isCalendarOpen.value = true;
};

const submit = async () => {
  loading.value = true;
  try {
    const token = localStorage.getItem('token');
    
    const response = await fetch(`${API_URL}/rooms`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        name: f.theme,
        description: f.desc || null,
        currency: f.cur,
        goal_amount: 50000.00
      })
    });

    const data = await response.json();   // ← вынесли вверх

    console.log('🔍 Полный ответ от сервера:', data); // ← очень важно!

    if (!response.ok) {
      throw new Error(data.detail || 'Ошибка создания комнаты');
    }

    roomId.value = data.room_id;
    inviteCode.value = data.invite_code;

    if (!inviteCode.value) {
      console.warn('⚠️ invite_code не пришёл от бэкенда!');
    }

    success.value = true;

  } catch (e: any) {
    console.error(e);
    alert(e.message || 'Ошибка при создании комнаты');
  } finally {
    loading.value = false;
  }
};

const copy = async () => {
  if (!link.value) return;
  await navigator.clipboard.writeText(link.value);
  copied.value = true;
  setTimeout(() => copied.value = false, 2000);
};

const share = async () => {
  if (navigator.share && link.value) {
    await navigator.share({ 
      title: f.theme, 
      text: 'Присоединяйся к нашей группе!',
      url: link.value 
    });
  } else {
    copy();
  }
};
</script>

<style scoped>

input.inp::-webkit-outer-spin-button,
input.inp::-webkit-inner-spin-button {
  -webkit-appearance: none;
}
input.inp[type=number] {
  -moz-appearance: textfield;
  appearance: textfield;
}

:root {
  --t-yellow: #FFDD2D;
  --t-black: #000000;
  --t-white: #FFFFFF;
  --t-gray-bg: #F6F7F8;
  --t-gray-text: #9299A2;
  --t-dark-gray: #333333;
  --t-font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --t-border: #E2E8F0;
}

.page { 
  min-height: 100vh; 
  background: var(--t-white); 
  color: var(--t-black); 
  font-family: var(--t-font-family); 
  display: flex; 
  flex-direction: column; 
  align-items: center;
}

.header { 
  display: flex; 
  align-items: center; 
  padding: 12px 16px; 
  border-bottom: 1px solid var(--t-border); 
  width: 100%;
  max-width: 720px;
  box-sizing: border-box;
}

.icon-btn { 
  background: none; 
  border: none; 
  cursor: pointer; 
  padding: 8px; 
  color: var(--t-black);
  display: inline-flex; 
  align-items: center; 
  justify-content: center; 
  line-height: 0;      
}

h1 { 
  margin: 0; 
  flex: 1; 
  text-align: center; 
  font-size: 18px; 
  font-weight: 700;
  letter-spacing: -0.02em;
}

.spacer { width: 40px; }

.content { 
  flex: 1; 
  padding: 16px; 
  max-width: 720px; 
  margin: 0 auto; 
  width: 100%; 
  box-sizing: border-box; 
}

.t-card { 
  background: var(--t-gray-bg); 
  border-radius: 20px; 
  padding: 20px; 
  display: flex; 
  flex-direction: column; 
  gap: 16px;
  width: 100%;
}

.stacking {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 16px;
}

.success { 
  text-align: center; 
  align-items: center; 
}

.emoji { font-size: 48px; margin-bottom: 0; }
.success h2 { margin: 0; font-weight: 700; }
.success p { margin: 4px 0 20px; color: var(--t-gray-text); }

.field { display: flex; flex-direction: column; gap: 6px; }
.row { display: flex; gap: 12px; }
.flex-1 { flex: 1; }

label { 
  font-size: 13px; 
  font-weight: 600; 
  color: var(--t-dark-gray); 
  margin-left: 4px;
}

.inp {
  padding: 14px 16px; 
  border: 1px solid var(--t-border); 
  border-radius: 16px;
  font-size: 15px; 
  background: var(--t-white); 
  width: 100%; 
  box-sizing: border-box;
  outline: none; 
  transition: 0.2s; 
  font-family: inherit;
  color: var(--t-black);
}

.inp:focus { 
  border-color: var(--t-yellow); 
  box-shadow: 0 0 0 3px rgba(255, 221, 45, 0.2);
}

.inp.center { text-align: center; }
.inp.mono { font-family: monospace; font-size: 13px; color: var(--t-dark-gray); }

/* Стили для триггера даты */
.date-trigger {
  cursor: pointer;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%239299A2' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='4' width='18' height='18' rx='2' ry='2'%3E%3C/rect%3E%3Cline x1='16' y1='2' x2='16' y2='6'%3E%3C/line%3E%3Cline x1='8' y1='2' x2='8' y2='6'%3E%3C/line%3E%3Cline x1='3' y1='10' x2='21' y2='10'%3E%3C/line%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 16px center;
  background-size: 20px;
}

.date-trigger.disabled {
  opacity: 0.6;
  cursor: not-allowed;
  background-image: none;
}

.stepper { 
  display: flex; 
  gap: 8px; 
  padding: 8px;
  background: var(--t-white);
}

.s-btn {
  width: 44px; 
  border: 1px solid var(--t-border); 
  background: var(--t-gray-bg);
  border-radius: 12px; 
  font-size: 20px; 
  cursor: pointer; 
  color: var(--t-black);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: 0.2s;
}

.s-btn:hover {
  background: var(--t-yellow);
  border-color: var(--t-yellow);
}

.toggle { 
  display: grid; 
  grid-template-columns: 1fr 1fr; 
  gap: 8px; 
}

.t-opt {
  padding: 12px; 
  border: 1px solid var(--t-border); 
  background: var(--t-white);
  border-radius: 14px; 
  cursor: pointer; 
  font-size: 14px; 
  font-weight: 600;
  color: var(--t-dark-gray);
  transition: 0.2s;
}

.t-opt.on { 
  border-color: var(--t-yellow); 
  background: var(--t-yellow); 
  color: var(--t-black);
}

.t-button {
  background-color: var(--t-yellow);
  color: var(--t-black);
  border: none;
  padding: 16px 24px;
  border-radius: 16px;
  font-weight: 700;
  font-size: 16px;
  cursor: pointer;
  transition: transform 0.2s ease, background-color 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
}

.t-button:hover:not(:disabled) {
  transform: scale(1.02);
  background-color: #F7D000;
}

.t-button:disabled { 
  opacity: 0.6; 
  cursor: not-allowed; 
}

.t-button.sec {
  background: var(--t-gray-bg);
  color: var(--t-black);
  border: 1px solid var(--t-border);
}

.t-button.sec:hover {
  background: #E8EAED;
}

.t-button.pri {
  background: var(--t-yellow);
}

.link-box { 
  display: flex; 
  gap: 8px; 
  width: 100%; 
}

.btn.icon { 
  flex: 0 0 56px; 
  padding: 0; 
  font-size: 20px; 
  width: 56px;
}

.actions { 
  display: flex; 
  gap: 12px; 
  width: 100%;
  margin-top: 8px;
}

/* --- Стили Модального Окна --- */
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
  background: var(--t-white);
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
  color: var(--t-black);
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  color: var(--t-gray-text);
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  color: var(--t-black);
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

/* Темная тема */
@media (prefers-color-scheme: dark) {
  :root {
    --t-white: #000000;
    --t-gray-bg: #1A1A1A;
    --t-black: #FFFFFF;
    --t-dark-gray: #ECECEC;
    --t-gray-text: #828282;
    --t-border: #2C2C2C;
  }

  .inp, .s-btn, .t-opt { 
    background: #1A1A1A; 
    border-color: #2C2C2C; 
    color: #FFFFFF; 
  }

  .t-button.sec { 
    background: #1A1A1A; 
    color: #FFFFFF;
    border-color: #2C2C2C;
  }
  
  .t-button.sec:hover {
    background: #2C2C2C;
  }

  .stepper {
    background: #1A1A1A;
  }
  
  .t-opt.on {
    color: #000000;
  }
  
  .modal-content {
    background: #1A1A1A;
  }
}
</style>