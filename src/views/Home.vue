<template>
<div class="main-header to_center">
<h1>Мои группы</h1>
</div>

<!-- <div class="to_right_up small">
  <img :src="'https://pbs.twimg.com/profile_images/1760235806671659008/VTKfkPZ4_400x400.jpg'" />
</div> -->


<!-- Контейнер для сетки карточек -->
<div class="my-rooms-grid">
  <div 
    v-for="card in cards" 
    :key="card.id" 
    class="t-card-wrapper"
  >
    <div 
      class="t-card"
      @click="openRoom(card.id)"
    >
      <!-- Блок с изображением -->
      <div class="card-image-container">
        <img 
          :src="card.image || 'https://hdpic.club/uploads/posts/2021-12/1640345203_4-hdpic-club-p-samolet-letit-vektor-foto-7.jpg'" 
          alt="Group cover" 
          class="card-image"
        />
        <!-- Желтый акцент (фирменный стиль) -->
        <div class="card-status-dot"></div>
      </div>

      <!-- Контент карточки -->
      <div class="card-content">
        <h3 class="card-title">{{ card.name }}</h3>
        <span class="card-subtitle">Отправьтесь к путешествию</span>
      </div>
    </div>
  </div>
</div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';

// 1. Инициализируем роутер через хук (стандарт для Composition API)
const router = useRouter();

// 2. Описываем интерфейс
interface Card {
  id: number;
  name: string;
  image?: string
}
// 3. Создаем чистый массив объектов Card
const cards: Card[] = [
  { id: 1, name: "firstroom" },
  { id: 2, name: "secondroom" }
];

// 4. Исправляем функцию перехода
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
</style>
