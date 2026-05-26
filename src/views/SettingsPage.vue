<template>
  <div class="settings-page">
    <header class="page-header">
      <h1>Настройки</h1>
    </header>

    <div class="settings-container">

      <!-- Авторизация -->
      <div class="settings-card">
        <div class="card-header">
          <div class="left-item">
            <div class="icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/>
                <polyline points="10 17 15 12 10 7"/>
                <line x1="15" y1="12" x2="3" y2="12"/>
              </svg>
            </div>
          </div>
          <div class="center-item">
            <div class="card-content">
              <h3>Аккаунт</h3>
              <p v-if="userEmail">{{ userEmail }}</p>
              <p v-else>Вы авторизованы</p>
            </div>
          </div>
          <div class="right-item">
            <button class="logout-btn" @click="logout">
              Выйти
            </button>
          </div>
        </div>
      </div>

      <div class="settings-card">
        <div class="card-header">
          <div class="left-item">
            <div class="icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
            </div>
          </div>
          <div class="center-item">
            <div class="card-content">
              <h3>Версия</h3>
              <p>v1.0.0</p>
          </div>
          </div>
          <div class="right-item"></div>
        </div>
      </div>
      
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();

const isDarkMode = ref(false);
const userEmail = ref('');

// Функция для применения темы
const applyTheme = (theme: 'light' | 'dark') => {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
};

onMounted(() => {
  // Проверяем сохраненную тему в localStorage
  const savedTheme = localStorage.getItem('theme');
  
  if (savedTheme === 'dark') {
    isDarkMode.value = true;
    applyTheme('dark');
  } else if (savedTheme === 'light') {
    isDarkMode.value = false;
    applyTheme('light');
  } else {
    // Если нет сохраненной темы, определяем по системе
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    isDarkMode.value = prefersDark;
    applyTheme(prefersDark ? 'dark' : 'light');
  }
  
  // Загружаем email пользователя
  const email = localStorage.getItem('user_email');
  if (email) {
    userEmail.value = email;
  }
});

const toggleTheme = () => {
  if (isDarkMode.value) {
    applyTheme('dark');
  } else {
    applyTheme('light');
  }
};

const logout = async () => {
  localStorage.removeItem('token');
  await router.push('/');
};
</script>

<style scoped>
.settings-page {
  max-width: 1200px;
  margin: 0 auto;
  min-height: 100vh;
  padding-top: 40px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  color: var(--t-black, #000000);
  text-align: center;
  font-size: 2.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
  margin: 2rem 0 1.25rem;
  position: relative;
}

.page-header h1::after {
  content: '';
  display: block;
  width: 60px;
  height: 4px;
  background: var(--t-yellow, #FFDD2D);
  margin: 16px auto 0;
  border-radius: 2px;
}

.settings-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 800px;
  margin: 0 auto;
}

.settings-card {
  background: var(--t-gray-bg, #F6F7F8);
  border-radius: 20px;
  border: 1px solid #E2E8F0;
  transition: all 0.4s ease;
}

.settings-card:hover {
  transform: translateY(-5px);
  border-color: var(--t-yellow, #FFDD2D);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
}

.card-header {
  display: grid;
  grid-template-columns: 60px 1fr 60px;
  align-items: center;
  padding: 26px 28px;
  min-height: 90px;
}

.left-item { 
  justify-self: start;
}

.right-item { 
  justify-self: end; 
}

.center-item { 
  justify-self: center;
  text-align: center;
}

.icon {
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--t-white, #FFFFFF);
  border-radius: 14px;
  color: var(--t-black, #000000);
  border: 1px solid #E2E8F0;
}

.card-content {
  min-width: 0;
}

.card-content h3 {
  margin: 0 0 6px 0;
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--t-dark-gray, #333333);
}

.card-content p {
  margin: 0;
  font-size: 0.9rem;
  color: var(--t-gray-text, #9299A2);
}

/* Тогл переключатель */
.switch {
  position: relative;
  display: inline-block;
  width: 52px;
  height: 28px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #E2E8F0;
  transition: 0.4s;
  border-radius: 34px;
}

.slider:before {
  position: absolute;
  content: "";
  height: 22px;
  width: 22px;
  left: 3px;
  bottom: 3px;
  background-color: var(--t-white, #FFFFFF);
  transition: 0.4s;
  border-radius: 50%;
}

input:checked + .slider {
  background-color: var(--t-yellow, #FFDD2D);
}

input:checked + .slider:before {
  transform: translateX(24px);
}

/* Кнопка выхода */
.logout-btn {
  padding: 9px 18px;
  background: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  border: none;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.4s ease;
}

.logout-btn:hover {
  transform: scale(1.05);
  background-color: #F7D000;
}

.logout-btn:active {
  transform: scale(0.98);
}

/* Адаптивность */
@media (max-width: 768px) {
  .settings-page {
    padding: 80px 16px 100px 16px;
  }
  
  .page-header h1 {
    font-size: 1.875rem;
    margin-top: 1.5rem;
  }
  
  .card-header {
    gap: 12px;
    padding: 16px;
  }
  
  .icon {
    width: 40px;
    height: 40px;
  }
  
  .icon svg {
    width: 20px;
    height: 20px;
  }
  
  .card-content h3 {
    font-size: 0.95rem;
  }
  
  .card-content p {
    font-size: 0.8rem;
  }
  
  .switch {
    width: 44px;
    height: 24px;
  }
  
  .slider:before {
    height: 18px;
    width: 18px;
    left: 3px;
    bottom: 3px;
  }
  
  input:checked + .slider:before {
    transform: translateX(20px);
  }
  
  .logout-btn {
    padding: 6px 12px;
    font-size: 0.75rem;
  }
}
</style>
