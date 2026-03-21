<template>
<!-- Контейнер навигации -->
<div class="nav-trigger-zone">
 <nav class="nav-wrapper">
    <div class="nav-container glass-effect">
      
      <!-- Кнопка: Настройки -->
      <button 
        class="nav-item" 
        :class="{ active: isSettingsPath }"
        @click="navigateTo('/settings')"
        aria-label="Настройки"
      >
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" />
          <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z" />
        </svg>
        <span class="tooltip">Настройки</span>
      </button>

      <!-- Кнопка: Создать (Акцентная) -->
      <button 
        class="nav-item primary-action" 
        @click="navigateTo('/create')"
        aria-label="Создать"
      >
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <line x1="12" y1="5" x2="12" y2="19"></line>
          <line x1="5" y1="12" x2="19" y2="12"></line>
        </svg>
      </button>

      <!-- Кнопка: Домой -->
      <button 
        v-if="!isHomePath" 
        class="nav-item" 
        :class="{ active: isHomePath }"
        @click="navigateTo('/')"
        aria-label="Домой"
      >
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z"></path>
          <polyline points="9 22 9 12 15 12 15 22"></polyline>
        </svg>
        <span class="tooltip">Домой</span>
      </button>

    </div>
  </nav>
</div>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import { computed } from 'vue';
import '../styles.css'

const route = useRoute();
const router = useRouter();

const isHomePath = computed(() => route.path === '/');
const isSettingsPath = computed(() => route.path === '/settings');

const navigateTo = (path: string) => {
  router.push(path);
};
</script>

<style scoped>
/* Переменные для легкой настройки */
:root {
  --nav-bg: rgba(255, 255, 255, 0.85);
  --nav-border: rgba(0, 0, 0, 0.05);
  --nav-active: #3b82f6; /* Синий цвет */
  --nav-text: #64748b;
}

.nav-wrapper {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  z-index: 2;
  display: flex;
  justify-content: center; /* Центрируем на десктопе */
  
  padding-bottom: env(safe-area-inset-bottom); 
}

.nav-container {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 0.75rem 1.5rem;
  border-radius: 100px;
  
  /* Эффект матового стекла */
  background: var(--nav-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--nav-border);
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
  
  transition: all 0.3s ease;
}

.nav-item {
  background: none;
  border: none;
  cursor: pointer;
  padding: 0.5rem;
  border-radius: 50%;
  color: var(--nav-text);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-item .icon {
  width: 24px;
  height: 24px;
  transition: transform 0.2s;
}

/* Hover эффекты */
.nav-item:hover {
  background: rgba(0, 0, 0, 0.05);
  color: #000;
  transform: translateY(-2px);
}

.nav-item:hover .icon {
  transform: scale(1.1);
}

/* Active состояние */
.nav-item.active {
  color: var(--nav-active);
  background: rgba(59, 130, 246, 0.1);
}

.nav-item.active .icon {
  transform: scale(1.15);
}

/* Акцентная кнопка (Создать) */
.primary-action {
  background: var(--nav-active);
  color: var(--t-black);
  padding: 0.8rem;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
  margin: 0 0.5rem;
}

.primary-action:hover {
  background: var(--t-yellow);
  transform: translateY(-4px) scale(1.05);
  box-shadow: 0 8px 16px rgba(59, 130, 246, 0.5);
}

.primary-action .icon {
  width: 28px;
  height: 28px;
}

.nav-trigger-zone {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 100px; /* Та самая зона активации */
  z-index: 2;
  display: flex;
  justify-content: center;
  align-items: flex-end; /* Панель прижата к низу внутри зоны */
}

.nav-wrapper {
  /* ease-out делает движение естественным: быстрый старт и мягкая остановка */
  transition: transform 0.2s ease-out, opacity 0.2s ease-in;
  
  /* Скрываем вниз полностью */
  transform: translateY(120%); 
  opacity: 0;
  
  /* Отступ от края в активном состоянии */
  padding-bottom: 2rem; 
  padding-bottom: calc(0.1rem + env(safe-area-inset-bottom));
}

.nav-trigger-zone:hover .nav-wrapper,
.nav-trigger-zone:active .nav-wrapper {
  transform: translateY(0);
  opacity: 1;
}

@media (max-width: 767px) {
  .nav-wrapper {
    transform: translateY(110%);
  }
}

/* Тултипы (подписи) */
.tooltip {
  position: absolute;
  bottom: -30px;
  font-size: 12px;
  font-weight: 500;
  background: #1e293b;
  color: white;
  padding: 4px 8px;
  border-radius: 6px;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.2s;
  white-space: nowrap;
}

.nav-item:hover .tooltip {
  opacity: 1;
}

/* --- АДАПТИВНОСТЬ --- */

/* Мобильные устройства (до 768px) */
@media (max-width: 767px) {
  .nav-wrapper {
    justify-content: flex-start; /* Или center, если хотите по центру */
    padding: 0.5rem 1rem;
  }

  .nav-container {
    width: 100%;
    max-width: 500px; /* Ограничиваем ширину на планшетах */
    justify-content: space-around;
    border-radius: 20px; /* Менее скругленные углы */
    padding: 0.8rem 1rem;
  }
  
  .tooltip {
    display: none; /* Скрываем подписи на мобильных, чтобы не мешали */
  }
  
  .primary-action {
    padding: 0.6rem;
  }
}

/* Десктоп (от 768px) - Стиль "Dock" */
@media (min-width: 768px) {
  .nav-wrapper {
    bottom: 2rem; /* Приподнимаем от края экрана */
  }
  
  .nav-container {
    /* На десктопе панель уже и компактнее */
    padding: 0.5rem 2rem; 
  }
}
</style>