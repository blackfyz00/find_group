<template>
  <div class="room-container">
    <!-- Верхняя панель -->
    <div class="top-bar">
      <button class="back-btn" @click="goBack" aria-label="Назад">←</button>
      <h2 class="room-title">{{ roomName }}</h2>
    </div>

    <!-- Компонент круга -->
    <BudgetCircle 
      :current-amount="currentAmount" 
      :max-amount="maxAmount" 
      :currency="currency"
      @click="goToBreakdown"
    />

    <!-- Чат / активность -->
    <div class="chat-section">
      <div class="chat-header">
        <h3>Активность</h3>
        <span class="chat-count">{{ messages.length }} сообщений</span>
      </div>

      <!-- Список сообщений -->
      <ChatMessagesList 
        :messages="messages" 
        :current-user-id="currentUserId"
      />

      <!-- Форма ввода (теперь отдельный компонент) -->
      <ChatInputForm 
        :is-sending="isSending" 
        @submit="handleSendMessage"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import BudgetCircle from '../components/room/budgetCircle.vue'; 
import ChatMessagesList from '../components/room/chatMessagesList.vue';
import ChatInputForm from '../components/room/chatInputForm.vue'; // Новый импорт

const router = useRouter();
const route = useRoute();
const roomId = computed(() => parseInt(route.params.id as string, 10));

// Данные комнаты
const roomName = ref('Загрузка...');
const currentAmount = ref(0);
const maxAmount = ref(0);
const currency = ref('RUB');
const currentUserId = ref<number | null>(null); 
const env_ip = import.meta.env.VITE_API_IP
const apiUrl = `${env_ip}:8000`;

// Сообщения
const messages = ref<any[]>([]); 
// newMessage больше не нужен здесь, он внутри ChatInputForm
const isSending = ref(false);

// Утилиты
const goBack = () => router.back();
const goToBreakdown = () => {
  router.push(`/room/${roomId.value}/breakdown`);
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
    
    currentUserId.value = payload.user_id || payload.sub; 
  } catch (e) {
    console.warn("Не удалось декодировать токен");
  }

  try {
    const res = await fetch(`http://${apiUrl}/rooms/${roomId.value}`, {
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
    const res = await fetch(`http://${env_ip}:8000/rooms/${roomId.value}/messages`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ content: text })
    });

    if (!res.ok) throw new Error('Ошибка отправки');

    const newMsg = await res.json();
    messages.value.push(newMsg);
    // Форма сама очистила поле после эмитта, но если бы нам нужно было управление очисткой из родителя,
    // мы могли бы передать пропс clearKey или использовать ref. 
    // В текущей реализации форма очищает себя сама сразу после emit.

  } catch (err) {
    console.error('Ошибка отправки сообщения:', err);
    alert('Не удалось отправить сообщение');
    // Примечание: если ошибка, поле в форме уже очищено. 
    // Если нужно оставить текст при ошибке, логику очистки в ChatInputForm нужно усложнить.
  } finally {
    isSending.value = false;
  }
};

onMounted(loadRoomData);
</script>

<style scoped>
.room-container {
  display: flex;
  flex-direction: column;
  height: 90vh;
  padding: 20px;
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

/* Стили формы ввода удалены отсюда, они теперь в ChatInputForm.vue */

@media (prefers-color-scheme: dark) {
  .room-container { background-color: #000; color: #fff; }
  .back-btn { color: #fff; }
}
</style>