<template>
  <header class="breakdown-header">
    <!-- Кнопка Назад -->
    <button 
      type="button"
      class="back-btn" 
      @click="$emit('back')" 
      aria-label="Вернуться назад"
    >
      <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M19 12H5M12 19l-7-7 7-7"/>
      </svg>
    </button>
    
    <!-- Панель заголовка и действий -->
    <div class="header-content">
      <h1 class="page-title">Вклады в бюджет</h1>
      
      <button 
        type="button"
        class="add-btn" 
        @click="$emit('add')"
        aria-label="Добавить новый вклад"
        title="Добавить вклад"
      >
        <span class="btn-icon" aria-hidden="true">➕</span>
        <span class="btn-text">Добавить</span>
      </button>
    </div>
  </header>
</template>

<script setup lang="ts">
defineEmits<{
  (e: 'back'): void;
  (e: 'add'): void;
}>();
</script>

<style scoped>
/* Основной контейнер хедера */
.breakdown-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  background: var(--card-bg);
  border-bottom: 1px solid var(--border-color);
  position: sticky;
  top: 0;
  z-index: 1;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

/* Кнопка Назад */
.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: transparent;
  border: none;
  border-radius: 50%;
  color: var(--text-primary);
  cursor: pointer;
  transition: background-color 0.2s, transform 0.1s;
  flex-shrink: 0;
}

.back-btn:hover {
  background-color: #f1f5f9;
}

.back-btn:active {
  transform: scale(0.95);
}

.icon {
  width: 24px;
  height: 24px;
}

/* Контентная часть (Заголовок + Кнопка добавить) */
.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: 1;
  min-width: 0; /* Prevents flex item overflow */
}

.page-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Кнопка Добавить */
.add-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  background-color: #3b82f6;
  color: white;
  border: none;
  border-radius: 9999px;
  font-weight: 500;
  font-size: 0.875rem;
  cursor: pointer;
  transition: background-color 0.2s, transform 0.1s;
  white-space: nowrap;
}

.add-btn:hover {
  background-color: #2563eb;
}

.add-btn:active {
  transform: scale(0.98);
}

.btn-icon {
  font-size: 1rem;
  line-height: 1;
}

/* === Адаптивность === */

/* Мобильные устройства (< 768px) */
@media (max-width: 767px) {
  .breakdown-header {
    padding: 0.75rem 1rem;
    gap: 0.5rem;
  }

  .back-btn {
    width: 36px;
    height: 36px;
    margin-right: 0.25rem;
  }

  .header-content {
    /* На мобильных заголовок по центру, кнопка справа абсолютно или через flex */
    position: relative;
  }

  .page-title {
    font-size: 1.125rem;
    text-align: center;
    width: 100%;
    padding-right: 40px; /* Reserve space for button visual balance */
  }

  .add-btn {
    position: absolute;
    right: 0;
    top: 50%;
    transform: translateY(-50%);
    padding: 0.5rem;
    border-radius: 50%;
    width: 40px;
    height: 40px;
    justify-content: center;
  }

  .btn-text {
    display: none;
  }

  .btn-icon {
    font-size: 1.25rem;
  }
}

/* Десктоп и планшеты (>= 768px) */
@media (min-width: 768px) {
  .breakdown-header {
    padding: 1rem 2rem;
  }

  .header-content {
    gap: 1rem;
  }

  .page-title {
    text-align: left;
    padding-right: 0;
  }

  .add-btn {
    position: static;
    transform: none;
    margin-left: auto; /* Push to right if needed, or keep next to title */
  }

  .btn-text {
    display: inline;
  }
}
</style>