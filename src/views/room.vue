<template>
  <div class="room-container">
    
    <!-- 1. Верхняя панель с кнопкой добавления -->
    <div class="top-bar">
      <button class="back-btn" @click="goBack">←</button>
      <h2 class="room-title">Квартира</h2>
      
      <!-- Кнопка добавления бюджета (справа сверху) -->
      <button class="add-budget-btn" @click="openModal" title="Добавить расход">
        <span>➕</span>
      </button>
    </div>

    <!-- 2. Центральный круг с суммой (Визуализация) -->
    <div class="center-visualizer">
      <div class="amount-circle">
        <div class="circle-content">
          <span class="label">Бюджет</span>
          <span class="amount">{{ formattedAmount }}</span>
          <span class="sub-amount">из 150 000 ₽</span>
        </div>
        <!-- Декоративное кольцо (прогресс) -->
        <svg class="progress-ring" width="280" height="280">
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

    <!-- 3. Чат (снизу) -->
    <div class="chat-section">
      <div class="chat-header">
        <h3>Активность</h3>
        <span class="chat-count">12 новых</span>
      </div>
      
      <div class="chat-messages">
        <!-- Сообщение системы -->
        <div class="message system">
          <span>📊 Бюджет на месяц обновлен</span>
        </div>

        <!-- Сообщение собеседника -->
        <div class="message left">
          <div class="avatar">A</div>
          <div class="bubble">
            <p>Оплатил интернет, 900р</p>
            <span class="time">14:20</span>
          </div>
        </div>

        <!-- Мое сообщение -->
        <div class="message right">
          <div class="bubble yellow">
            <p>Принято, добавил в расходы</p>
            <span class="time">14:22</span>
          </div>
        </div>
        
        <!-- Заглушка для скролла -->
        <div style="height: 20px;"></div>
      </div>
    </div>

    <!-- Модалка (заготовка) -->
    <div v-if="isModalOpen" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <h3>Добавить расход</h3>
        <p>Здесь будет форма...</p>
        <button class="t-button" @click="closeModal">Закрыть</button>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
// Пока заглушка, логику напишем во втором заходе
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const isModalOpen = ref(false);

// Данные для демонстрации
const currentAmount = 85000;
const maxAmount = 150000;

const formattedAmount = computed(() => {
  return new Intl.NumberFormat('ru-RU').format(currentAmount) + ' ₽';
});

// Расчет обводки круга (SVG)
const radius = 130;
const circumference = 2 * Math.PI * radius;
const progress = currentAmount / maxAmount;
const circleOffset = computed(() => {
  return circumference - (progress * circumference);
});

const goBack = () => router.back();
const openModal = () => isModalOpen.value = true;
const closeModal = () => isModalOpen.value = false;
</script>

<style scoped>
/* Контейнер страницы */
.room-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 20px;
  padding-bottom: 100px; /* Отступ под нижнее меню */
  position: relative;
  background-color: var(--t-white);
  color: var(--t-black);
}

/* --- 1. Верхняя панель --- */
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  position: relative;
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
  cursor: pointer;
  padding: 8px;
  color: var(--t-black);
}

/* Кнопка добавления (справа сверху) */
.add-budget-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background-color: var(--t-yellow);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(255, 221, 45, 0.4);
  transition: transform 0.2s ease, background-color 0.2s;
}

.add-budget-btn:hover {
  transform: scale(1.1) rotate(90deg);
  background-color: #F7D000;
}

.add-budget-btn:active {
  transform: scale(0.95);
}

/* --- 2. Центральный круг --- */
.center-visualizer {
  flex: 1; /* Занимает все свободное место, центрируя круг */
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
}

.amount-circle {
  position: relative;
  width: 280px;
  height: 280px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.circle-content {
  position: absolute;
  text-align: center;
  z-index: 2;
  display: flex;
  flex-direction: column;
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
  font-weight: 500;
}

/* SVG Прогресс бар */
.progress-ring {
  position: absolute;
  top: 0;
  left: 0;
  transform: rotate(-90deg); /* Начало сверху */
  width: 100%;
  height: 100%;
  z-index: 1;
}

.progress-ring__circle-bg {
  stroke: var(--t-gray-bg);
}

.progress-ring__circle-fill {
  stroke: var(--t-yellow);
  stroke-linecap: round;
  stroke-dasharray: 816; /* 2 * PI * 130 ≈ 816 */
  stroke-dashoffset: 0;
  transition: stroke-dashoffset 1s ease-in-out;
}

.visualizer-hint {
  margin-top: 20px;
  font-size: 13px;
  color: var(--t-gray-text);
}

/* --- 3. Чат --- */
.chat-section {
  background: var(--t-gray-bg);
  border-radius: 24px 24px 0 0;
  padding: 20px;
  display: flex;
  flex-direction: column;
  max-height: 40vh;
  box-shadow: 0 -4px 20px rgba(0,0,0,0.05);
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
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

.chat-messages {
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding-right: 4px;
}

/* Скроллбар для чата */
.chat-messages::-webkit-scrollbar {
  width: 4px;
}
.chat-messages::-webkit-scrollbar-thumb {
  background: #ccc;
  border-radius: 4px;
}

/* Сообщения */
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
  background: rgba(0,0,0,0.05);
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
  box-shadow: 0 2px 5px rgba(0,0,0,0.05);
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

/* --- Модалка (базовая) --- */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.5);
  backdrop-filter: blur(4px);
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-content {
  background: var(--t-white);
  padding: 30px;
  border-radius: 24px;
  width: 90%;
  max-width: 400px;
  text-align: center;
  box-shadow: 0 20px 40px rgba(0,0,0,0.2);
}

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .room-container {
    background-color: var(--t-white); /* В темной теме это черный из root */
    color: var(--t-black); /* В темной теме это белый из root */
  }
  
  .back-btn {
    color: var(--t-black);
  }
  
  .amount {
    color: var(--t-black);
  }
  
  .bubble {
    background: #2a2a2a;
    color: var(--t-black);
  }
  
  .bubble.yellow {
    color: #000;
  }
  
  .message.system span {
    background: #333;
    color: #aaa;
  }
  
  .avatar {
    background: #444;
    color: #ccc;
  }
}
</style>