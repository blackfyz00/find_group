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
        <span class="chat-count">{{ newMessagesCount }} новых</span>
      </div>

      <div class="chat-messages">
        <div class="message system">
          <span>📊 Бюджет на месяц обновлен</span>
        </div>

        <div class="message left">
          <div class="avatar">А</div>
          <div class="bubble">
            <p>Оплатил интернет, 900 ₽</p>
            <span class="time">14:20</span>
          </div>
        </div>

        <div class="message right">
          <div class="bubble yellow">
            <p>Принято, добавил в расходы</p>
            <span class="time">14:22</span>
          </div>
        </div>

        <div class="chat-spacer"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();
const roomId = computed(() => route.params.id as string);

const roomName = ref('Квартира');
const currentAmount = ref(85000);
const maxAmount = ref(150000);
const currency = ref('RUB');

const formatCurrency = (value: number) =>
  new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: currency.value,
    maximumFractionDigits: 0,
  }).format(value);

const formattedAmount = computed(() => formatCurrency(currentAmount.value));

const radius = 130;
const circumference = 2 * Math.PI * radius;

const circleOffset = computed(() => {
  const progress = Math.min(currentAmount.value / maxAmount.value, 1);
  return circumference - progress * circumference;
});

const goBack = () => router.back();

const goToBreakdown = () => {
  router.push(`/room/${roomId.value}/breakdown`);
};

const newMessagesCount = ref(12);

const loadRoomData = async () => {
  try {
    const res = await fetch(`/api/rooms/${roomId.value}`);
    if (!res.ok) throw new Error('Network response was not ok');
    const data = await res.json();

    roomName.value = data.name;
    currentAmount.value = data.budget.current;
    maxAmount.value = data.budget.limit;
    currency.value = data.budget.currency;
  } catch (err) {
    console.warn('API unavailable → using mock data', err);
  }
};

onMounted(loadRoomData);
</script>

<style scoped>
.room-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 20px;
  padding-bottom: 100px;
  background-color: var(--t-white);
  color: var(--t-black);
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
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
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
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
  flex-shrink: 0;
  max-height: 40vh;
  box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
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
  flex: 1;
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

/* Темная тема (если используешь prefers-color-scheme) */
@media (prefers-color-scheme: dark) {
  .room-container {
    background-color: #000;
    color: #fff;
  }

  .back-btn,
  .amount {
    color: #fff;
  }

  .bubble {
    background: #2a2a2a;
    color: #fff;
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