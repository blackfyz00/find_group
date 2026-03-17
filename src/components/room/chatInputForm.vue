<template>
  <form class="chat-input-area" @submit.prevent="handleSubmit">
    <input 
      v-model="localMessage" 
      type="text" 
      placeholder="Напишите сообщение..." 
      class="chat-input"
      :disabled="isSending"
      aria-label="Введите сообщение"
    />
    <button 
      type="submit" 
      class="send-btn" 
      :disabled="!localMessage.trim() || isSending"
      aria-label="Отправить сообщение"
    >
      <span v-if="!isSending" class="icon">➤</span>
      <span v-else class="loader">...</span>
    </button>
  </form>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';

// Пропсы
const props = defineProps<{
  isSending: boolean;
}>();

// Эмиты
const emit = defineEmits<{
  (e: 'submit', text: string): void;
}>();

// Локальное состояние ввода
const localMessage = ref('');

// Обработчик отправки
const handleSubmit = () => {
  const text = localMessage.value.trim();
  if (!text) return;

  // Отправляем текст родителю
  emit('submit', text);
  
  // Очищаем поле сразу после эмитта (родитель сам решит, когда реально очистить, если нужна оптимистичность)
  // Но в данном паттерне обычно очищаем здесь, так как родитель уже получил данные
  localMessage.value = '';
};

// Если вдруг нужно сбросить поле извне (например, при ошибке сети, хотя лучше управлять через props)
// Пока оставим простую модель: родитель эмиттит -> мы чистим.
</script>

<style scoped>
.chat-input-area {
  display: flex;
  gap: 10px;
  padding: 15px 0 0 0;
  background: transparent;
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

.chat-input:disabled {
  background-color: #f9f9f9;
  cursor: not-allowed;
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

.icon {
  line-height: 1;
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
  .chat-input { background: #222; border-color: #444; color: #fff; }
  .chat-input:disabled { background: #333; }
}
</style>