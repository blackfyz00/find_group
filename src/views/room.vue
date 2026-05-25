<template>
  <div class="room-container">
    <!-- Верхняя панель -->
    <div class="top-bar">
      <button class="back-btn" @click="goBack" aria-label="Назад">←</button>
      <h2 class="room-title">{{ roomName }}</h2>
    </div>

    <!-- Компонент круга -->
    <BudgetCircle
      v-if="!isChatExpanded" 
      :current-amount="currentAmount" 
      :max-amount="maxAmount" 
      :currency="currency"
      @click="goToBreakdown"
    />

    <div :class="['chat-section', { 'full-screen': isChatExpanded }]">
      
      <!-- Шапка чата (нажми, чтобы свернуть/развернуть) -->
      <div class="chat-header" @click="toggleChat">
        <div class="header-left">
          <h3>Активность</h3>
          <span class="chat-count">{{ messages.length }} сообщений</span>
        </div>
        
        <!-- Кнопка-переключатель -->
        <span class="expand-icon">
          {{ isChatExpanded ? '↙ Свернуть' : '↗ Во весь экран' }}
        </span>
      </div>

      <!-- Список сообщений (всегда внутри этого блока) -->
      <ChatMessagesList 
        :messages="messages" 
        :current-user-id="currentUserId"
      />

      <!-- Форма ввода (всегда внутри этого блока) -->
      <ChatInputForm 
        :is-sending="isSending" 
        @submit="handleSendMessage"
      />
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted} from 'vue';
import { useRouter, useRoute } from 'vue-router';
import BudgetCircle from '../components/room/budgetCircle.vue'; 
import ChatMessagesList from '../components/room/chatMessagesList.vue';
import ChatInputForm from '../components/room/chatInputForm.vue'; // Новый импорт
import { API_URL } from '../utils/ip_get';

const router = useRouter();
const route = useRoute();
const roomId = computed(() => parseInt(route.params.id as string, 10));

// Данные комнаты
const roomName = ref('Загрузка...');
const currentAmount = ref(0);
const maxAmount = ref(0);
const currency = ref('RUB');
const currentUserId = ref<number | null>(null); 
const apiUrl = `${API_URL}`;

// Сообщения
const isChatExpanded = ref(false);
const messages = ref<any[]>([]); 
const socket = ref<WebSocket | null>(null);
const isSending = ref(false);

// Утилиты
const goBack = () => router.back();
const goToBreakdown = () => {
  router.push(`/room/${roomId.value}/breakdown`);
};

const toggleChat = () => {
  isChatExpanded.value = !isChatExpanded.value;
};

const connectWS = () => {
  const token = localStorage.getItem('token');
  if (!token) return;

  // Формируем URL (меняем http на ws)
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  // Удаляем протокол из API_URL, чтобы склеить правильно
  const host = API_URL.replace(/^https?:\/\//, '');
  const wsUrl = `${wsProtocol}//${host}/ws/rooms/${roomId.value}`;

  socket.value = new WebSocket(wsUrl);

  socket.value.onmessage = (event) => {
    const data = JSON.parse(event.data);
    const exists = messages.value.some(m => m.message_id === data.message_id);
    if (!exists) {
      messages.value.push(data); 
    }
  };

  socket.value.onclose = () => {
    console.warn("WebSocket закрыт. Попытка переподключения через 3 сек...");
    setTimeout(connectWS, 3000);
  };
};

const loadRoomData = async () => {
  const token = localStorage.getItem('token');
  if (!token) {
  console.warn("Токен отсутствует");
  return;
  }
  try {
    const base64Payload = token.split('.')[1] ?? ''; 
    const payload = JSON.parse(atob(base64Payload)); 
    
    currentUserId.value = Number(payload.user_id);
  } catch (e) {
    console.warn("Не удалось декодировать токен");
  }

  try {
    const res = await fetch(`${apiUrl}/rooms/${roomId.value}`, {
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
    messages.value = (data.messages || []).reverse();

  } catch (err) {
    console.error('Ошибка загрузки данных:', err);
  }
};

// Новая функция-обработчик, которую вызывает форма
const handleSendMessage = async (text: string) => {
  const token = localStorage.getItem('token');
  if (!token) return;

  isSending.value = true;
  try {
    const res = await fetch(`${API_URL}/rooms/${roomId.value}/messages`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ content: text })
    });

    if (!res.ok) throw new Error('Ошибка отправки');
    
    // ВАЖНО: Мы НЕ делаем messages.value.push(newMsg) здесь!
    // Сообщение прилетит автоматически через socket.onmessage для всех.
    
  } catch (err) {
    console.error('Ошибка отправки:', err);
    alert('Не удалось отправить');
  } finally {
    isSending.value = false;
  }
};

onMounted(async () => {
  await loadRoomData(); // Сначала база
  connectWS();           // Потом "живой" эфир
});

onUnmounted(() => {
  if (socket.value) socket.value.close(); // Закрываем при уходе
});
</script>

<style scoped>
.room-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 3rem;
  background-color: var(--t-white);
  color: var(--t-black);
  box-sizing: border-box;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  flex-shrink: 0;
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

/* Контейнер чата */
.chat-section {
  background: var(--t-gray-bg);
  border-radius: 24px 24px 0 0;
  padding: 20px;
  flex-shrink: 0;
  height: 45vh; 
  max-height: 600px;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.05);
  display: flex;
  transition: all 0.3s ease;
  flex-direction: column;
  box-sizing: border-box;
}

.chat-section.full-screen {
  left: 0;
  position: fixed;
  top: 12px;
  bottom: 0;
  justify-content: center;
  padding: 36px; 
  max-height: 800px;
  width: 100%;
  height: 100%;
  z-index: 10;
  background: white;
  display: flex;
  flex-direction: column;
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

/* Стили формы ввода удалены отсюда, они теперь в ChatInputForm.vue */

@media (prefers-color-scheme: dark) {
  .room-container { background-color: #000; color: #fff; }
  .back-btn { color: #fff; }
}
</style>