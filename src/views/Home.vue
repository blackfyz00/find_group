<template>
  <div class="main-header to_center">
    <h1>Мои группы</h1>
  </div>

  <div class="my-rooms-grid">
    <!-- v-for теперь работает с массивом из API -->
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
          <!-- Заменили card.image на card.image_url -->
          <img 
            :src="card.image_url" 
            alt="Group cover" 
            class="card-image"
          />
          <div class="card-status-dot"></div>
        </div>

        <div class="card-content">
          <h3 class="card-title">{{ card.name }}</h3>
          <!-- Можно выводить описание, если оно есть -->
          <span class="card-subtitle">{{ card.description || 'Отправьтесь к путешествию' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
import { API_URL } from '../utils/ip_get';

// 1. Интерфейс теперь полностью совпадает с RoomOut (Backend)
interface Room {
  room_id: number;
  name: string;
  description?: string;
  currency: string;
  created_at: string;
  image_url?: string; // Поле из бэкенда
}

// 2. Делаем массив реактивным (сначала пустой)
const cards = ref<Room[]>([]);

// 3. Функция для запроса данных
const fetchRooms = async () => {
  const token = localStorage.getItem('token');

  try {
    // В MVP пока хардкодим user_id = 1
    const userId = 1; 
    const response = await fetch(`${API_URL}/users/${userId}/rooms`, {
    // const response = await fetch(`${API_URL}:8000/users/${userId}/rooms`, {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    }
  });
    
    if (!response.ok) throw new Error('Ошибка при загрузке');
    
    cards.value = await response.json();
  } catch (error) {
    console.error("Не удалось получить список комнат:", error);
  }
};

// 4. Вызываем загрузку при монтировании компонента
onMounted(() => {
  fetchRooms();
});

const openRoom = (id: number) => {
  router.push(`/room/${id}`);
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
