<template>
  <div class="auth-container">
    <h1>Регистрация</h1>
    
    <p class="main-text">
      Создайте аккаунт, чтобы начать работу с приложением.
    </p>

    <form 
      class="form" 
      :class="{ 'error': hasError, 'shake-animation': isShaking }"
      @submit.prevent="handleRegister"
    >
      <h2>Новый аккаунт</h2>

      <transition name="fade">
        <p v-if="hasError" class="error-message">
          ❌ {{ errorMessage }}
        </p>
      </transition>

      <div class="form-group">
        <label for="username">Имя пользователя</label>
        <input 
          type="text" 
          id="username" 
          v-model="username" 
          placeholder="username" 
          required
          :class="{ 'input-error': hasError }"
        />
      </div>

      <div class="form-group">
        <label for="email">Email адрес</label>
        <input 
          type="email" 
          id="email" 
          v-model="email" 
          placeholder="name@example.com" 
          required
          :class="{ 'input-error': hasError }"
        />
      </div>

      <div class="form-group">
        <label for="password">Пароль</label>
        <input 
          type="password" 
          id="password" 
          v-model="password" 
          placeholder="password" 
          required
          :class="{ 'input-error': hasError }"
        />
      </div>

      <button type="submit" class="submit-btn" :disabled="isLoading">
        {{ isLoading ? 'Регистрация...' : 'Зарегистрироваться' }}
      </button>

      <p class="register-link">
        Уже есть аккаунт? 
        <router-link to="/login" class="link">Войти</router-link>
      </p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { nextTick } from 'vue';
import { API_URL } from '../utils/ip_get';

const router = useRouter();

const username = ref<string>('');
const email = ref<string>('');
const password = ref<string>('');
const isLoading = ref<boolean>(false);
const hasError = ref<boolean>(false);
const isShaking = ref<boolean>(false);
const errorMessage = ref<string>('');

const handleRegister = async () => {
  isLoading.value = true;
  hasError.value = false;
  errorMessage.value = '';

  try {
    const response = await fetch(`${API_URL}/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: username.value.trim(),
        email: email.value.trim().toLowerCase(),
        password: password.value
      })
    });

    if (!response.ok) {
      const errorData = await response.json();

      // ←←← Главное улучшение
      let message = 'Ошибка регистрации';

      if (errorData.detail) {
        if (Array.isArray(errorData.detail)) {
          // Ошибки валидации Pydantic
          message = errorData.detail
            .map((err: any) => err.msg || err.message || JSON.stringify(err))
            .join('. ');
        } else if (typeof errorData.detail === 'string') {
          message = errorData.detail;
        } else {
          message = JSON.stringify(errorData.detail);
        }
      }

      throw new Error(message);
    }

    const data = await response.json();
    
    localStorage.setItem('token', data.access_token);
    router.push('/');
    
  } catch (error: any) {
    hasError.value = true;
    errorMessage.value = error.message || 'Неизвестная ошибка';

    // Анимация тряски
    await nextTick();
    isShaking.value = true;
    setTimeout(() => isShaking.value = false, 500);

    // Скрываем ошибку через 10 секунд
    setTimeout(() => {
      hasError.value = false;
    }, 10000);
    
  } finally {
    isLoading.value = false;
  }
};

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

.auth-container {
  text-align: center;
  margin-top: 4rem;
  min-height: 80vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  color: var(--t-black, #000000);
}

h1 {
  font-size: 2.25rem;
  color: var(--t-black, #000000);
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 0.5rem;
  position: relative;
  display: inline-block;
}

h1::after {
  content: '';
  display: block;
  width: 40px;
  height: 4px;
  background: var(--t-yellow, #FFDD2D);
  border-radius: 2px;
  margin: 8px auto 0;
}

.main-text {
  font-size: 1rem;
  color: var(--t-gray-text, #9299A2);
  max-width: 400px;
  line-height: 1.5;
  margin-bottom: 2rem;
  font-weight: 400;
}

.form {
  width: 100%;
  max-width: 440px;
  padding: 32px;
  background: var(--t-gray-bg, #F6F7F8);
  border-radius: 24px;
  border: 1px solid transparent;
  position: relative;
  overflow: hidden;
  text-align: left;
  box-sizing: border-box;
  transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
}

@media (prefers-color-scheme: dark) {
  .form {
    background: var(--t-gray-bg, #1A1A1A);
    border: 1px solid #2C2C2C;
  }
}

.form.error {
  border-color: #FF3B30;
}

.form h2 {
  font-size: 1.5rem;
  color: var(--t-black, #000000);
  margin: 0 0 24px 0;
  text-align: center;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--t-dark-gray, #333333);
  letter-spacing: -0.01em;
}

.form-group input {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #E2E8F0;
  border-radius: 12px;
  font-size: 1rem;
  font-family: inherit;
  color: var(--t-black, #000000);
  background-color: var(--t-white, #FFFFFF);
  transition: all 0.2s ease;
  outline: none;
  box-sizing: border-box;
  font-weight: 500;
}

.form-group input::placeholder {
  color: var(--t-gray-text, #9299A2);
}

.form-group input:focus {
  border-color: var(--t-black, #000000);
  box-shadow: 0 0 0 2px rgba(0, 0, 0, 0.1);
  background-color: var(--t-white, #fff);
}

.form.error .form-group input {
  border-color: #FF3B30;
  background-color: rgba(255, 59, 48, 0.03);
}

.form.error .form-group input:focus {
  border-color: #FF3B30;
  box-shadow: 0 0 0 2px rgba(255, 59, 48, 0.15);
}

.submit-btn {
  width: 100%;
  padding: 16px;
  background-color: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  border: none;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  box-shadow: none;
  margin-top: 8px;
  transition: transform 0.4s ease, background-color 0.4s ease;
  letter-spacing: -0.01em;
}

.submit-btn:hover:not(:disabled) {
  transform: scale(1.02);
  background-color: #F7D000;
}

.submit-btn:active:not(:disabled) {
  transform: scale(0.98);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
  background-color: var(--t-gray-text, #9299A2);
}

.register-link {
  margin-top: 24px;
  font-size: 0.9rem;
  color: var(--t-gray-text, #9299A2);
  text-align: center;
  font-weight: 400;
}

.link {
  color: var(--t-black, #000000);
  text-decoration: underline;
  text-underline-offset: 4px;
  font-weight: 600;
  transition: color 0.2s;
}

.link:hover {
  color: var(--t-yellow, #FFDD2D);
  text-decoration-thickness: 2px;
}

.error-message {
  color: #FF3B30;
  font-size: 0.875rem;
  text-align: center;
  font-weight: 600;
  border-radius: 8px;
  margin: 0 0 20px 0;
  min-height: 1.4em;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 59, 48, 0.05);
  padding: 8px 0;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-6px); }
  20%, 40%, 60%, 80% { transform: translateX(6px); }
}

.shake-animation {
  animation: shake 0.4s cubic-bezier(.36,.07,.19,.97) both;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (max-width: 600px) {
  .auth-container {
    margin-top: 2rem;
    padding: 0 16px;
  }

  .form {
    padding: 24px 20px;
    border-radius: 20px;
  }
  
  h1 {
    font-size: 1.75rem;
  }

  .error-message {
    font-size: 0.8rem;
  }
  
  .submit-btn:hover:not(:disabled) {
    transform: scale(1);
  }
}

@media (prefers-color-scheme: dark) {
  h1, h2, .form-group label, .link {
    color: var(--t-black, #FFFFFF);
  }
  
  .form-group input {
    color: var(--t-black, #FFFFFF);
    background-color: #2C2C2C;
    border-color: #333333;
  }
  
  .form-group input:focus {
    border-color: var(--t-white, #FFFFFF);
  }
  
  .register-link {
    color: var(--t-gray-text, #828282);
  }
}
</style>