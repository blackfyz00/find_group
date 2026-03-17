<template>
  <div class="calendar-wrapper">
    <div class="preHead">
      <div class="stdBtn" @click="prevMonth">←</div>
      <div class="CalendBtn" @click="openMonthPicker">
        {{ `${thisMonth} ${currentDate.getFullYear()}` }}
      </div>
      <div class="stdBtn" @click="nextMonth">→</div>
    </div>

    <div class="CalendarHead">
      <span v-for="day in nameDays" :key="day">{{ day }}</span>
    </div>

    <div class="CalendarBody">
      <div
        v-for="(day, index) in days"
        :key="index"
        class="day-cell"
        :class="{
          'other-month': day.isOtherMonth,
          'today': day.isToday,
          'weekend': day.isWeekend,
          'selected': day.isSelected,
          'in-range': day.isInRange || day.isHovered
        }"
        @click="handleDayClick(day)"
        @mouseenter="handleDayHover(day)"
        @mouseleave="hoverDate = ''"
      >
        {{ day.date }}
        <!-- Убран notesStore, так как он не передан -->
      </div>
    </div>

    <!-- Заглушка, если компонент MonthPickerModal не подключен глобально -->
    <!-- Если у вас есть файл MonthPickerModal.vue, раскомментируйте импорт и использование -->
    <!-- 
    <MonthPickerModal
      v-model="isMonthPickerOpen"
      :current-date="currentDate"
      @select="onMonthSelect"
    /> 
    -->
    
    <!-- Временная реализация выбора месяца (если модалки нет) -->
    <div v-if="isMonthPickerOpen" class="month-picker-simple">
      <select v-model="tempMonth" @change="changeMonth">
        <option v-for="(m, i) in months" :key="i" :value="i">{{ m }}</option>
      </select>
      <input type="number" v-model="tempYear" @change="changeMonth" style="width: 80px">
      <button @click="isMonthPickerOpen = false">OK</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';

const props = defineProps({
  initialStart: String,
  initialEnd: String,
  mode: { type: String, default: 'range' },
  showNotes: { type: Boolean, default: false } // Исправлено: добавлена запятая выше, если бы она была нужна
});

const emit = defineEmits(['date-selected', 'confirm', 'cancel']);

const currentDate = ref(new Date());
const selectedStart = ref(props.initialStart || '');
const selectedEnd = ref(props.initialEnd || '');
const isMonthPickerOpen = ref(false);
const hoverDate = ref('');

// Для простого селектора месяца
const tempMonth = ref(currentDate.value.getMonth());
const tempYear = ref(currentDate.value.getFullYear());
const months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'];

const nameDays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'];

const thisMonth = computed(() => 
  currentDate.value.toLocaleString('ru-RU', { month: 'short' })
);

// Следим за внешними изменениями (когда открываем модалку)
watch(() => props.initialStart, (val) => { if (val) selectedStart.value = val; });
watch(() => props.initialEnd, (val) => { if (val) selectedEnd.value = val; });

const days = computed(() => {
  const year = currentDate.value.getFullYear();
  const month = currentDate.value.getMonth();
  
  const firstDay = new Date(year, month, 1);
  const lastDay = new Date(year, month + 1, 0);
  const startOffset = (firstDay.getDay() + 6) % 7; 
  
  const result = [];
  const todayStr = new Date().toISOString().split('T')[0];
  
  for (let i = startOffset - 1; i >= 0; i--) {
    const date = new Date(year, month, -i);
    result.push(makeDayObj(date, true, todayStr));
  }
  
  for (let i = 1; i <= lastDay.getDate(); i++) {
    const date = new Date(year, month, i);
    result.push(makeDayObj(date, false, todayStr));
  }
  
  while (result.length < 42) {
    const date = new Date(year, month + 1, result.length - lastDay.getDate() + 1);
    result.push(makeDayObj(date, true, todayStr));
  }
  
  return result;
});

const makeDayObj = (date, isOtherMonth, todayStr) => {
  const dateStr = date.toISOString().split('T')[0];
  return {
    date: date.getDate(),
    fullDate: dateStr,
    dateKey: dateStr.replace(/-/g, ''),
    isOtherMonth,
    isToday: dateStr === todayStr,
    isWeekend: [0, 6].includes(date.getDay()),
    isSelected: (dateStr === selectedStart.value) || (dateStr === selectedEnd.value),
    isInRange: selectedStart.value && selectedEnd.value && 
               dateStr > selectedStart.value && dateStr < selectedEnd.value,
    isHovered: hoverDate.value && selectedStart.value && !selectedEnd.value &&
               dateStr >= selectedStart.value && dateStr <= hoverDate.value
  };
};

const prevMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() - 1, 1);
};

const nextMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() + 1, 1);
};

const openMonthPicker = () => {
  tempMonth.value = currentDate.value.getMonth();
  tempYear.value = currentDate.value.getFullYear();
  isMonthPickerOpen.value = true;
};

const changeMonth = () => {
  currentDate.value = new Date(tempYear.value, tempMonth.value, 1);
  isMonthPickerOpen.value = false;
};

const handleDayClick = (day) => {
  if (day.isOtherMonth) {
    const [y, m] = day.fullDate.split('-');
    currentDate.value = new Date(Number(y), Number(m) - 1, 1);
    return;
  }
  
  if (props.mode === 'single') {
    emit('confirm', { start: day.fullDate, end: day.fullDate });
    return;
  }
  
  // Range mode
  if (!selectedStart.value || (selectedStart.value && selectedEnd.value)) {
    selectedStart.value = day.fullDate;
    selectedEnd.value = '';
    emit('date-selected', { date: day.fullDate, type: 'start' });
  } else if (day.fullDate >= selectedStart.value) {
    selectedEnd.value = day.fullDate;
    emit('date-selected', { date: day.fullDate, type: 'end' });
    emit('confirm', { start: selectedStart.value, end: selectedEnd.value });
  } else {
    selectedStart.value = day.fullDate;
    selectedEnd.value = '';
    emit('date-selected', { date: day.fullDate, type: 'start' });
  }
};

const handleDayHover = (day) => {
  if (selectedStart.value && !selectedEnd.value) {
    hoverDate.value = day.fullDate;
  }
};
</script>

.calendar-wrapper {
  background: var(--t-gray-bg);
  border-radius: 24px;
  padding: 20px;
  max-width: 350px;
  user-select: none;
  font-family: var(--t-font-family);
}

/* Шапка: Месяц и стрелки */
.preHead {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.CalendBtn {
  font-weight: 700;
  font-size: 18px;
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 12px;
  transition: background 0.3s;
  text-transform: capitalize;
}

.CalendBtn:hover {
  background: rgba(0, 0, 0, 0.05);
}

.stdBtn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-radius: 50%;
  font-size: 20px;
  transition: background 0.3s;
}

.stdBtn:hover {
  background: var(--t-yellow);
}

/* Дни недели */
.CalendarHead {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 10px;
}

.CalendarHead span {
  text-align: center;
  font-size: 13px;
  font-weight: 600;
  color: var(--t-gray-text);
  padding: 5px 0;
}

/* Сетка календаря */
.CalendarBody {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px; /* Небольшой зазор для эффекта диапазона */
}

.day-cell {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 15px;
  font-weight: 500;
  border-radius: 12px; /* Фирменное скругление */
  transition: all 0.2s ease;
  position: relative;
  z-index: 1;
}

/* Состояния дней */
.day-cell:hover:not(.other-month) {
  background: var(--t-white);
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.other-month {
  color: #D1D5DB;
  cursor: default;
}

.today {
  color: var(--t-black);
  font-weight: 800;
  text-decoration: underline;
  text-underline-offset: 4px;
}

.weekend {
  color: #FF4B4B; /* Т-Банк часто выделяет выходные красным */
}

/* Выделение (Single & Range) */
.selected {
  background-color: var(--t-black) !important;
  color: var(--t-white) !important;
}

/* Подсветка диапазона */
.in-range {
  background-color: var(--t-yellow);
  border-radius: 0; /* Делаем сплошную полосу в диапазоне */
  color: var(--t-black);
}

/* Скругления для краев диапазона */
.day-cell.selected:first-of-type, 
.day-cell.in-range:nth-child(7n+1) {
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
}

.day-cell.in-range:nth-child(7n) {
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
}

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .day-cell:hover:not(.other-month) {
    background: #333;
  }
  .selected {
    background-color: var(--t-yellow) !important;
    color: var(--t-black) !important;
  }
  .in-range {
    background-color: rgba(255, 221, 45, 0.2);
    color: var(--t-white);
  }
  .other-month {
    color: #444;
  }
}

/* Простой селектор месяца (заглушка) */
.month-picker-simple {
  margin-top: 15px;
  padding: 10px;
  background: var(--t-white);
  border-radius: 12px;
  display: flex;
  gap: 10px;
  border: 1px solid #E2E8F0;
}

<style>
.calendar-wrapper {
  background: var(--t-gray-bg);
  border-radius: 24px;
  padding: 20px;
  max-width: 350px;
  user-select: none;
  font-family: var(--t-font-family);
}

/* Шапка: Месяц и стрелки */
.preHead {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.CalendBtn {
  font-weight: 700;
  font-size: 18px;
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 12px;
  transition: background 0.3s;
  text-transform: capitalize;
}

.CalendBtn:hover {
  background: rgba(0, 0, 0, 0.05);
}

.stdBtn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-radius: 50%;
  font-size: 20px;
  transition: background 0.3s;
}

.stdBtn:hover {
  background: var(--t-yellow);
}

/* Дни недели */
.CalendarHead {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 10px;
}

.CalendarHead span {
  text-align: center;
  font-size: 13px;
  font-weight: 600;
  color: var(--t-gray-text);
  padding: 5px 0;
}

/* Сетка календаря */
.CalendarBody {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px; /* Небольшой зазор для эффекта диапазона */
}

.day-cell {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 15px;
  font-weight: 500;
  border-radius: 12px; /* Фирменное скругление */
  transition: all 0.2s ease;
  position: relative;
  z-index: 1;
}

/* Состояния дней */
.day-cell:hover:not(.other-month) {
  background: var(--t-white);
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.other-month {
  color: #D1D5DB;
  cursor: default;
}

.today {
  color: var(--t-black);
  font-weight: 800;
  text-decoration: underline;
  text-underline-offset: 4px;
}

.weekend {
  color: #FF4B4B; /* Т-Банк часто выделяет выходные красным */
}

/* Выделение (Single & Range) */
.selected {
  background-color: var(--t-black) !important;
  color: var(--t-white) !important;
}

/* Подсветка диапазона */
.in-range {
  background-color: var(--t-yellow);
  border-radius: 0; /* Делаем сплошную полосу в диапазоне */
  color: var(--t-black);
}

/* Скругления для краев диапазона */
.day-cell.selected:first-of-type, 
.day-cell.in-range:nth-child(7n+1) {
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
}

.day-cell.in-range:nth-child(7n) {
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
}

/* Темная тема */
@media (prefers-color-scheme: dark) {
  .day-cell:hover:not(.other-month) {
    background: #333;
  }
  .selected {
    background-color: var(--t-yellow) !important;
    color: var(--t-black) !important;
  }
  .in-range {
    background-color: rgba(255, 221, 45, 0.2);
    color: var(--t-white);
  }
  .other-month {
    color: #444;
  }
}

/* Простой селектор месяца (заглушка) */
.month-picker-simple {
  margin-top: 15px;
  padding: 10px;
  background: var(--t-white);
  border-radius: 12px;
  display: flex;
  gap: 10px;
  border: 1px solid #E2E8F0;
}
</style>