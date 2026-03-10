<template>
  <div class="room-container">
    <!-- Верхняя панель -->
    <div class="top-bar">
      <button class="back-btn" @click="goBack" aria-label="Назад">←</button>
      <h2 class="room-title">{{ roomName }}</h2>
    </div>

    <!-- Центральный круг с бюджетом -->
    <div class="center-visualizer">
      <div
        class="amount-circle"
        @click="goToBreakdown"
        role="button"
        tabindex="0"
        @keydown.enter="goToBreakdown"
      >
        <div class="circle-content">
          <span class="label">Бюджет</span>
          <span class="amount">{{ formattedAmount }}</span>
          <span class="sub-amount">из {{ formatCurrency(maxAmount) }}</span>
        </div>

        <svg class="progress-ring" width="280" height="280" aria-hidden="true">
          <circle
            class="progress-ring__circle-bg"
            stroke-width="12"
            fill="transparent"
            r="130"
            cx="140"
            cy="140"
          />
          <circle
            class="progress-ring__circle-fill"
            stroke-width="12"
            fill="transparent"
            r="130"
            cx="140"
            cy="140"
            :style="{ strokeDashoffset: circleOffset }"
          />
        </svg>
      </div>
      <p class="visualizer-hint">Нажмите на круг для деталей</p>
    </div>

    <!-- Чат / активность -->
    <div class="chat-section">
      <div class="chat-header">
        <h3>Активность</h3>
        <span class="chat-count">{{ newMessagesCount }} сообщений</span>
      </div>

      <div class="chat-messages" ref="messagesContainer">
        <!-- Динамические сообщения -->
        <div 
          v-for="msg in messages" 
          :key="msg.message_id" 
          :class="['message', msg.user_id === currentUserId ? 'right' : 'left']"
        >
          <div v-if="msg.user_id !== currentUserId" class="avatar">
            {{ msg.username?.[0] || '?' }}
          </div>
          <div :class="['bubble', msg.user_id === currentUserId ? 'yellow' : '']">
            <p>{{ msg.content }}</p>
            <span class="time">{{ formatTime(msg.created_at) }}</span>
          </div>
        </div>
        
        <div v-if="messages.length === 0" class="message system">
          <span>Тут пока пусто. Будьте первым!</span>
        </div>
        
        <div class="chat-spacer"></div>
      </div>

      <!-- НОВАЯ ФОРМА ОТПРАВКИ -->
      <form class="chat-input-area" @submit.prevent="sendMessage">
        <input 
          v-model="newMessage" 
          type="text" 
          placeholder="Напишите сообщение..." 
          class="chat-input"
          :disabled="isSending"
        />
        <button 
          type="submit" 
          class="send-btn" 
          :disabled="!newMessage.trim() || isSending"
          aria-label="Отправить"
        >
          <span v-if="!isSending">➤</span>
          <span v-else class="loader">...</span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();
const roomId = computed(() => parseInt(route.params.id as string, 10));

// Основные данные комнаты
const roomName = ref('Загрузка...');
const currentAmount = ref(0);
const maxAmount = ref(0);
const currency = ref('RUB');
const currentUserId = ref<number | null>(null); 

// Сообщения и ввод
const messages = ref<any[]>([]); 
const newMessage = ref(''); // Переменная для поля ввода
const isSending = ref(false); // Статус отправки
const messagesContainer = ref<HTMLElement | null>(null); // Ссылка на контейнер для скролла

const newMessagesCount = computed(() => messages.value.length);

// Утилиты
const formatCurrency = (value: number) =>
  new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: currency.value,
    maximumFractionDigits: 0,
  }).format(value);

const formattedAmount = computed(() => formatCurrency(currentAmount.value));

const formatTime = (dateString: string) => {
  if (!dateString) return '';
  return new Date(dateString).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
};

const radius = 130;
const circumference = 2 * Math.PI * radius;

const circleOffset = computed(() => {
  if (maxAmount.value === 0) return circumference;
  const progress = Math.min(currentAmount.value / maxAmount.value, 1);
  return circumference - progress * circumference;
});

const goBack = () => router.back();

const loadRoomData = async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }

  try {
    const payload = JSON.parse(atob(token.split('.')[1])); 
    currentUserId.value = payload.user_id || payload.sub; 
  } catch (e) {
    console.warn("Не удалось декодировать токен");
  }

  try {
    const res = await fetch(`http://localhost:8000/rooms/${roomId.value}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });

    if (!res.ok) throw new Error('Комната не найдена');
    
    const data = await res.json();

    roomName.value = data.name;
    currentAmount.value = Number(data.current_budget);
    maxAmount.value = Number(data.goal_amount);
    currency.value = data.currency;
    messages.value = data.messages || [];
    
    // Прокрутка вниз после загрузки
    await nextTick();
    scrollToBottom();

  } catch (err) {
    console.error('Ошибка загрузки данных:', err);
  }
};

// --- ЛОГИКА ОТПРАВКИ СООБЩЕНИЯ ---
const sendMessage = async () => {
  const text = newMessage.value.trim();
  if (!text || isSending.value) return;

  const token = localStorage.getItem('token');
  if (!token) return;

  isSending.value = true;

  try {
    const res = await fetch(`http://localhost:8000/rooms/${roomId.value}/messages`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ content: text })
    });

    if (!res.ok) {
      throw new Error('Ошибка отправки');
    }

    const newMsg = await res.json();
    
    // Добавляем сообщение в локальный список сразу (оптимистичный UI)
    // Если сервер возвращает полный объект сообщения с ID и временем
    messages.value.push(newMsg);
    
    // Очищаем поле
    newMessage.value = '';
    
    // Скроллим вниз
    await nextTick();
    scrollToBottom();

  } catch (err) {
    console.error('Ошибка отправки сообщения:', err);
    alert('Не удалось отправить сообщение');
  } finally {
    isSending.value = false;
  }
};

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
};

const goToBreakdown = () => {
  router.push(`/room/${roomId.value}/breakdown`);
};

onMounted(loadRoomData);
</script>

<style scoped>
.room-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 20px;
  /* Убрал padding-bottom: 100px, так как футер теперь часть потока внутри chat-section */
  background-color: var(--t-white);
  color: var(--t-black);
  box-sizing: border-box; /* Важно, чтобы padding не ломал высоту */
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  flex-shrink: 0; /* Чтобы панель не сжималась */
}

.room-title {
  font-size: 20px;
  font-weight: 700;
  margin: 0;
}

.back-btn {
  background: none;
  border: none;
  font-size: 24px;
  padding: 8px;
  color: var(--t-black);
  cursor: pointer;
}

/* ── Круг ── */
.center-visualizer {
  flex: 1; /* Занимает все свободное место */
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 0; /* Важно для flex-контейнеров со скроллом внутри */
}

.amount-circle {
  position: relative;
  width: 280px;
  height: 280px;
  cursor: pointer;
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
}

.label {
  font-size: 14px;
  color: var(--t-gray-text);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.amount {
  font-size: 36px;
  font-weight: 800;
  color: var(--t-black);
  line-height: 1;
}

.sub-amount {
  font-size: 14px;
  color: var(--t-gray-text);
}

.progress-ring {
  position: absolute;
  inset: 0;
  transform: rotate(-90deg);
  z-index: 1;
}

.progress-ring__circle-bg {
  stroke: var(--t-gray-bg);
}

.progress-ring__circle-fill {
  stroke: var(--t-yellow);
  stroke-linecap: round;
  stroke-dasharray: 816;
  transition: stroke-dashoffset 1s ease-in-out;
}

.visualizer-hint {
  margin-top: 20px;
  font-size: 13px;
  color: var(--t-gray-text);
}

/* ── Чат ── */
.chat-section {
  background: var(--t-gray-bg);
  border-radius: 24px 24px 0 0;
  padding: 20px;
  flex-shrink: 0; /* Не даем чату сжиматься меньше контента, если нужно */
  /* ИЗМЕНЕНО: Пусть занимает разумную часть экрана, но не фиксированные 40vh */
  height: 45vh; 
  max-height: 600px;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  flex-shrink: 0;
}

.chat-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}

.chat-count {
  font-size: 12px;
  background: var(--t-yellow);
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 700;
  color: var(--t-black);
}

/* ОБЪЕДИНЕННЫЙ И ИСПРАВЛЕННЫЙ КЛАСС */
.chat-messages {
  flex: 1; /* Растягивается на всю доступную высоту внутри chat-section */
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 10px; /* Перенес padding сюда */
  min-height: 0; /* Критично для работы скролла во Flexbox */
}

.chat-messages::-webkit-scrollbar {
  width: 4px;
}
.chat-messages::-webkit-scrollbar-thumb {
  background: #ccc;
  border-radius: 4px;
}

.message {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  max-width: 85%;
}

.message.left {
  align-self: flex-start;
}

.message.right {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message.system {
  align-self: center;
  justify-content: center;
  max-width: 100%;
}

.message.system span {
  font-size: 12px;
  color: var(--t-gray-text);
  background: rgba(0, 0, 0, 0.05);
  padding: 4px 12px;
  border-radius: 12px;
}

.avatar {
  width: 32px;
  height: 32px;
  background: #ddd;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  color: #555;
  flex-shrink: 0;
}

.bubble {
  background: var(--t-white);
  padding: 10px 14px;
  border-radius: 16px;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
}

.message.right .bubble {
  border-bottom-left-radius: 16px;
  border-bottom-right-radius: 4px;
}

.bubble.yellow {
  background: var(--t-yellow);
  color: var(--t-black);
  font-weight: 500;
}

.bubble p {
  margin: 0;
  font-size: 14px;
  line-height: 1.4;
}

.bubble .time {
  font-size: 10px;
  opacity: 0.7;
  display: block;
  text-align: right;
  margin-top: 4px;
}

/* Форма ввода */
.chat-input-area {
  display: flex;
  gap: 10px;
  padding: 15px 0 0 0; /* Убрал боковые паддинги, если они есть у родителя */
  background: transparent; /* Фон теперь у chat-section */
  border-top: 1px solid rgba(0,0,0,0.05);
  margin-top: 10px;
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
  padding: 12px 15px;
  border-radius: 25px;
  border: 1px solid #ddd;
  outline: none;
  font-size: 16px;
  transition: border-color 0.2s;
  background: #fff;
}

.chat-input:focus {
  border-color: #facc15;
}

.send-btn {
  width: 45px;
  height: 45px;
  border-radius: 50%;
  border: none;
  background-color: #facc15;
  color: #000;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s, opacity 0.2s;
  flex-shrink: 0;
}

.send-btn:disabled {
  background-color: #eee;
  color: #aaa;
  cursor: not-allowed;
  transform: none;
}

.send-btn:not(:disabled):active {
  transform: scale(0.95);
}

.loader {
  font-size: 14px;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .room-container {
    background-color: #000;
    color: #fff;
  }
  .back-btn, .amount { color: #fff; }
  .bubble { background: #2a2a2a; color: #fff; }
  .bubble.yellow { color: #000; }
  .message.system span { background: #333; color: #aaa; }
  .avatar { background: #444; color: #ccc; }
  .chat-input { background: #222; border-color: #444; color: #fff; }
}
</style>