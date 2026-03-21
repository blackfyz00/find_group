// src/composables/useRoom.ts
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import type { Room, Message, RoomResponse, Budget } from '@/types/room';

export function useRoom(roomId: string) {
  const router = useRouter();
  
  // ── Состояние ──
  const room = ref<Room | null>(null);
  const messages = ref<Message[]>([]);
  const unreadCount = ref(0);
  const isLoading = ref(false);
  const isSending = ref(false);
  const currentUserId = ref<string | null>(null);
  const env_ip = import.meta.env.VITE_API_IP

  // ── Вычисляемые свойства (удобные обертки над типами) ──
  
  // Бюджет: деструктурируем для удобного доступа в шаблоне
  const budget = computed(() => room.value?.budget || {} as Budget);
  
  // Прогресс заполнения бюджета (0...1)
  const progress = computed(() => {
    const b = budget.value;
    if (!b?.limit || b.limit === 0) return 0;
    return Math.min(b.current / b.limit, 1);
  });
  
  // Форматированная сумма для отображения
  const formattedCurrent = computed(() => 
    formatCurrency(budget.value.current, budget.value.currency)
  );
  
  const formattedLimit = computed(() => 
    formatCurrency(budget.value.limit, budget.value.currency)
  );

  // ── Утилиты ──
  
  const formatCurrency = (value: number, currency: Budget['currency']) =>
    new Intl.NumberFormat('ru-RU', {
      style: 'currency',
      currency: currency,
      maximumFractionDigits: 0,
    }).format(value);

  const formatTime = (isoString: string) => {
    if (!isoString) return '';
    return new Date(isoString).toLocaleTimeString('ru-RU', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  // ── Инициализация пользователя ──
  
  const initUser = () => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return false;
    }
    try {
      // Добавляем ?? '', чтобы превратить undefined в пустую строку
      const base64Part = token.split('.')[1] ?? '';
      const payload = JSON.parse(atob(base64Part));
      
      currentUserId.value = payload.user_id || payload.sub || null;
      return true;
    } catch (e) {
      console.warn('Не удалось декодировать токен', e);
      return false;
    }

  };

  // ── Загрузка данных комнаты ──
  
  const loadRoom = async () => {
    isLoading.value = true;
    const token = localStorage.getItem('token');
    
    if (!initUser() || !token) {
      isLoading.value = false;
      return;
    }

    try {
      const res = await fetch(`http://${env_ip}:8000/rooms/${roomId}`, {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (!res.ok) {
        if (res.status === 404) throw new Error('Комната не найдена');
        throw new Error(`Ошибка загрузки: ${res.status}`);
      }
      
      const data: RoomResponse = await res.json();

      // Маппим ответ на наши реактивные переменные
      room.value = data.room;
      messages.value = data.messages.map(msg => ({
        ...msg,
        // Автоматически помечаем сообщения текущего пользователя
        is_current_user: msg.sender_id === currentUserId.value
      }));
      unreadCount.value = data.meta.unread_count;

    } catch (err) {
      console.error('Ошибка загрузки комнаты:', err);
      // Можно добавить тоаст или редирект при ошибке
      if (err instanceof Error && err.message === 'Комната не найдена') {
        router.push('/');
      }
    } finally {
      isLoading.value = false;
    }
  };

  // ── Отправка сообщения ──
  
  const sendMessage = async (content: string): Promise<boolean> => {
    if (!content.trim() || isSending.value || !room.value) return false;
    
    const token = localStorage.getItem('token');
    if (!token) return false;

    isSending.value = true;

    try {
      const res = await fetch(`http://${env_ip}:8000/rooms/${roomId}/messages`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ content })
      });

      if (!res.ok) throw new Error('Ошибка отправки сообщения');

      const newMessage: Message = await res.json();
      
      // Оптимистичное обновление: добавляем сообщение с флагом текущего пользователя
      messages.value.push({
        ...newMessage,
        is_current_user: newMessage.sender_id === currentUserId.value
      });
      
      return true;
    } catch (err) {
      console.error('Ошибка отправки:', err);
      alert('Не удалось отправить сообщение');
      return false;
    } finally {
      isSending.value = false;
    }
  };

  // ── Навигация ──
  
  const goBack = () => router.back();
  
  const goToBreakdown = () => {
    router.push(`/room/${roomId}/breakdown`);
  };
  
  const goToParticipants = () => {
    router.push(`/room/${roomId}/participants`);
  };

  // ── Публичный API композабла ──
  
  return {
    // State
    room,
    messages,
    unreadCount,
    isLoading,
    isSending,
    currentUserId,
    
    // Computed helpers (удобные обертки)
    budget,
    progress,
    formattedCurrent,
    formattedLimit,
    formatTime,
    
    // Actions
    loadRoom,
    sendMessage,
    goBack,
    goToBreakdown,
    goToParticipants,
  };
}