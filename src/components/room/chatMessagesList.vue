<template>
  <div class="chat-messages" ref="containerRef">
    <!-- Цикл по сообщениям -->
    <div 
      v-for="msg in messages" 
      :key="msg.message_id" 
      :class="['message', isOwnMessage(msg) ? 'right' : 'left']"
    >
      <!-- Аватар только для ЧУЖИХ сообщений (слева) -->
      <div v-if="!isOwnMessage(msg)" class="avatar">
        {{ getInitials(msg.username) }}
      </div>
      
      <!-- Пузырь сообщения -->
      <!-- Добавляем класс 'own-bubble' если сообщение моё -->
      <div :class="['bubble', isOwnMessage(msg) ? 'own-bubble' : '']">
        <p>{{ msg.content }}</p>
        <span class="time">{{ formatTime(msg.created_at) }}</span>
      </div>
    </div>
    
    <!-- Заглушка, если пусто -->
    <div v-if="messages.length === 0" class="message system">
      <span>Тут пока пусто. Будьте первым!</span>
    </div>
    
    <!-- Распорка для скролла -->
    <div class="chat-spacer"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, nextTick } from 'vue';

// Пропсы
const props = defineProps<{
  messages: any[];
  currentUserId: number | null;
}>();

// Эмиты (если понадобится сообщать родителю о событиях внутри списка)
const emit = defineEmits<{
  (e: 'scrolled-to-bottom'): void;
}>();

const containerRef = ref<HTMLElement | null>(null);

// Проверка: мое ли сообщение
const isOwnMessage = (msg: any) => {
  return Number(msg.user_id) === Number(props.currentUserId);
};

// Получение инициалов
const getInitials = (username?: string) => {
  return (username?.[0] ?? '?').toUpperCase();
};

// Форматирование времени
const formatTime = (dateString: string) => {
  if (!dateString) return '';
  return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

// Функция скролла вниз
const scrollToBottom = () => {
  if (containerRef.value) {
    containerRef.value.scrollTop = containerRef.value.scrollHeight;
    emit('scrolled-to-bottom');
  }
};

// Следим за изменением массива сообщений, чтобы скроллить вниз
watch(() => props.messages, () => {
  nextTick(() => {
    scrollToBottom();
  });
}, { deep: true });

onMounted(() => {
  // Скролл при первоначальной загрузке
  nextTick(() => {
    scrollToBottom();
  });
});

// Делаем метод доступным для родителя через ref, если нужно вызвать вручную
defineExpose({
  scrollToBottom
});
</script>

<style scoped>
.chat-messages {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 12px;
  padding: 10px;
  overflow-y: auto;
  min-height: 0; 
}

.chat-spacer {
  display: none; 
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
  width: fit-content;
}

.message.left {
  align-self: flex-start;
}

.message.right {
  align-self: flex-end;
  flex-direction: row;
}

.message.system {
  align-self: center;
  justify-content: center;
  max-width: 100%;
}

.bubble.own-bubble {
  background-color: #fff9c4; 
  border-radius: 16px 16px 4px 16px; 
  border-bottom-left-radius: 16px; 
  padding-right: 2rem;
  color: #000;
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

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .bubble { background: #2a2a2a; color: #fff; }
  .bubble.yellow { color: #000; }
  .message.system span { background: #333; color: #aaa; }
  .avatar { background: #444; color: #ccc; }
}
</style>