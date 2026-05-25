<template>
  <div class="main-header to_center">
    <h1>Мои группы</h1>
  </div>

  <!-- Если групп нет -->
  <div v-if="cards.length === 0" class="empty-state">
    <div class="empty-content">
      <div class="empty-emoji">🏠</div>
      <h3>Пока нет групп</h3>
      <p>Создайте первую группу и начните совместные путешествия или расходы</p>
      
      <button @click="createNewRoom" class="create-btn">
        Создать группу
      </button>
    </div>
  </div>

  <!-- Сетка с группами -->
  <div v-else class="my-rooms-grid">
    <div 
      v-for="card in cards" 
      :key="card.room_id" 
      class="t-card-wrapper"
    >
      <div 
        class="t-card"
        @click="openRoom(card.room_id)"
      >
        <div class="card-image-container">
          <img 
            :src="card.image_url" 
            alt="Group cover" 
            class="card-image"
          />
          <div class="card-status-dot"></div>
        </div>

        <div class="card-content">
          <h3 class="card-title">{{ card.name }}</h3>
          <span class="card-subtitle">{{ card.description || 'Отправьтесь к путешествию' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { API_URL } from '../utils/ip_get';

const router = useRouter();

interface Room {
  room_id: number;
  name: string;
  description?: string;
  currency: string;
  created_at: string;
  image_url?: string;
  invite_code?: string;
}

const cards = ref<Room[]>([]);

// Получаем user_id из токена (самый правильный способ)
const getCurrentUserId = (): number | null => {
  const token = localStorage.getItem('token');
  if (!token) return null;

  try {
    // Если элемента [1] нет, передастся пустая строка ''
    const payload = JSON.parse(atob(token.split('.')[1] ?? ''));
    return payload.user_id || payload.sub?.user_id || null;
  } catch {
    return null;
  }
};

const fetchRooms = async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    console.error("Нет токена");
    return;
  }

  const userId = getCurrentUserId();
  if (!userId) {
    console.error("Не удалось получить user_id из токена");
    return;
  }

  try {
    const response = await fetch(`${API_URL}/users/${userId}/rooms`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });

    if (!response.ok) {
      if (response.status === 403) {
        console.error("403: Нет прав доступа к комнатам этого пользователя");
      }
      throw new Error(`Ошибка ${response.status}`);
    }

    cards.value = await response.json();
  } catch (error) {
    console.error("Не удалось загрузить комнаты:", error);
  }
};

onMounted(() => {
  fetchRooms();
});

const openRoom = (id: number) => {
  router.push(`/room/${id}`);
};

const createNewRoom = () => {
  router.push('/create');
};
</script>

<style scoped>
/* --- Сетка для карточек (Grid) --- */
.my-rooms-grid {
  display: grid;
  /* Адаптивная сетка: карточки будут сами переноситься */
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 16px;
  padding: 20px;
  max-width: calc(100vw - 2rem);
  margin: 0 auto;
}

/* --- Обертка карточки (для анимаций) --- */
.t-card-wrapper {
  perspective: 1000px;
}

/* --- Стиль самой карточки --- */
.t-card {
  background: var(--t-gray-bg);
  border-radius: 24px;
  overflow: hidden; /* Чтобы картинка не вылезала за скругления */
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  border: 1px solid transparent; /* Резерв под бордер */
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
}

/* Эффект наведения (Desktop) */
@media (hover: hover) {
  .t-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 20px rgba(0,0,0,0.08);
    border-color: var(--t-yellow);
  }
  
  .t-card:hover .card-title {
    color: var(--t-yellow); /* Заголовок желтеет при наведении */
  }
}

/* Эффект нажатия (Mobile/Click) */
.t-card:active {
  transform: scale(0.97);
}

/* --- Изображение --- */
.card-image-container {
  position: relative;
  height: 140px; /* Фиксированная высота картинки */
  width: 100%;
  overflow: hidden;
}

.card-image {
  border-radius: 24px;
  width: 100%;
  height: 100%;
  object-fit: cover; /* Картинка заполняет блок, не искажаясь */
  transition: transform 0.5s ease;
}

/* Легкий зум картинки при наведении на карточку */
.t-card:hover {
  transform: scale(1.05);
}

/* Желтая точка (акцент) */
.card-status-dot {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 10px;
  height: 10px;
  background-color: var(--t-yellow);
  border-radius: 50%;
  box-shadow: 0 0 10px rgba(255, 221, 45, 0.5);
}

/* --- Текст внутри карточки --- */
.card-content {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.card-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--t-black);
  margin: 0;
  line-height: 1.2;
  transition: color 0.3s ease;
}

.card-subtitle {
  font-size: 13px;
  color: var(--t-gray-text);
  font-weight: 400;
}

/* Empty State — в стиле Т-Банка */
.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  padding: 40px 20px;
  text-align: center;
}

.empty-content {
  max-width: 360px;
}

.empty-emoji {
  font-size: 92px;
  margin-bottom: 24px;
  line-height: 1;
}

.empty-content h3 {
  font-size: 28px;
  font-weight: 700;
  color: var(--t-black);
  margin: 0 0 12px 0;
}

.empty-content p {
  font-size: 17px;
  color: var(--t-gray-text);
  line-height: 1.4;
  margin-bottom: 32px;
}

/* Кнопка в стиле Т-Банка */
.create-btn {
  background: var(--t-yellow);
  color: var(--t-black);
  font-weight: 700;
  font-size: 17px;
  padding: 16px 32px;
  border: none;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(255, 221, 45, 0.3);
}

.create-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 221, 45, 0.4);
}

.create-btn:active {
  transform: scale(0.96);
}

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .empty-content h3 {
    color: var(--t-white);
  }
}

/* --- Адаптация под темную тему --- */
@media (prefers-color-scheme: dark) {
  .t-card {
    background: var(--t-gray-bg);
    border: 1px solid #2C2C2C;
  }
  
  .card-title {
    color: var(--t-white);
  }
  
  .t-card:hover {
    border-color: var(--t-yellow);
    box-shadow: 0 10px 20px rgba(0,0,0,0.3);
  }
}

@media (max-width: 896px) {
.my-rooms-grid {
  /* Оставляем grid, но центрируем */
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); 
  justify-content: center;
}

.card-image-container {
  height: 100px; /* Уменьшаем высоту контейнера картинки, чтобы карточка стала компактнее */
}

.main-header.to_center {
  display: block;          /* Делаем блочным для работы margin */
  margin-left: auto;       /* Магическое выравнивание */
  margin-right: auto;      /* по центру */
  text-align: center;      /* Текст внутри заголовка по центру */
  width: fit-content;      /* Ширина только по контенту */
}
}

</style>
