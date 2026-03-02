<template>
  <div class="mini-calendar" :class="{ 'is-open': isOpen }">
    <!-- Шапка календаря -->
    <div class="calendar-header">
      <button class="cal-nav-btn" @click="prevMonth" type="button">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M19 12H5M12 19l-7-7 7-7"/>
        </svg>
      </button>
      
      <button class="cal-month-btn" @click="openMonthPicker" type="button">
        {{ currentMonthName }} {{ currentDate.getFullYear() }}
      </button>
      
      <button class="cal-nav-btn" @click="nextMonth" type="button">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M5 12h14M12 5l7 7-7 7"/>
        </svg>
      </button>
    </div>

    <!-- Дни недели -->
    <div class="calendar-weekdays">
      <span v-for="day in weekDays" :key="day" class="weekday">
        {{ day }}
      </span>
    </div>

    <!-- Дни месяца -->
    <div class="calendar-days">
      <button
        v-for="(day, index) in calendarDays"
        :key="index"
        type="button"
        class="day-btn"
        :class="{
          'other-month': day.isOtherMonth,
          'today': day.isToday,
          'selected': day.isSelected,
          'disabled': day.isDisabled
        }"
        :disabled="day.isDisabled"
        @click="selectDate(day)"
      >
        {{ day.date }}
      </button>
    </div>

    <!-- Кнопка "Сегодня" -->
    <button class="today-btn" @click="selectToday" type="button">
      Сегодня
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'

// === Types ===
interface CalendarDay {
  date: number
  fullDate: Date
  isOtherMonth: boolean
  isToday: boolean
  isSelected: boolean
  isDisabled: boolean
}

// === Props & Emits ===
const props = defineProps<{
  selectedDate?: Date | null
  minDate?: Date | null
  isOpen?: boolean
}>()

const emit = defineEmits<{
  (e: 'select', date: Date): void
  (e: 'close'): void
}>()

// === State ===
const currentDate = ref(new Date())
const isMonthPickerOpen = ref(false)

const weekDays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'] as const

const monthNames = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
] as const

// === Computed ===
const currentMonthName = computed((): string => {
  return monthNames[currentDate.value.getMonth()]!
})

const calendarDays = computed((): CalendarDay[] => {
  const year = currentDate.value.getFullYear()
  const month = currentDate.value.getMonth()
  
  const firstDayOfMonth = new Date(year, month, 1)
  const lastDayOfMonth = new Date(year, month + 1, 0)
  
  const startDayOfWeek = firstDayOfMonth.getDay() || 7 // Пн=1, Вс=7
  const daysFromPrevMonth = startDayOfWeek - 1
  
  const days: CalendarDay[] = []
  
  // Дни предыдущего месяца
  const prevMonthLastDay = new Date(year, month, 0).getDate()
  for (let i = daysFromPrevMonth - 1; i >= 0; i--) {
    const date = new Date(year, month - 1, prevMonthLastDay - i)
    days.push({
      date: prevMonthLastDay - i,
      fullDate: date,
      isOtherMonth: true,
      isToday: isToday(date),
      isSelected: isSelected(date),
      isDisabled: isDisabled(date)
    })
  }
  
  // Дни текущего месяца
  for (let i = 1; i <= lastDayOfMonth.getDate(); i++) {
    const date = new Date(year, month, i)
    days.push({
      date: i,
      fullDate: date,
      isOtherMonth: false,
      isToday: isToday(date),
      isSelected: isSelected(date),
      isDisabled: isDisabled(date)
    })
  }
  
  // Дни следующего месяца
  const remainingDays = 42 - days.length
  for (let i = 1; i <= remainingDays; i++) {
    const date = new Date(year, month + 1, i)
    days.push({
      date: i,
      fullDate: date,
      isOtherMonth: true,
      isToday: isToday(date),
      isSelected: isSelected(date),
      isDisabled: isDisabled(date)
    })
  }
  
  return days
})

// === Helpers ===
const isToday = (date: Date): boolean => {
  const today = new Date()
  return date.toDateString() === today.toDateString()
}

const isSelected = (date: Date): boolean => {
  if (!props.selectedDate) return false
  return date.toDateString() === props.selectedDate.toDateString()
}

const isDisabled = (date: Date): boolean => {
  if (!props.minDate) return false
  return date < props.minDate
}

// === Actions ===
const prevMonth = (): void => {
  currentDate.value = new Date(
    currentDate.value.getFullYear(),
    currentDate.value.getMonth() - 1,
    1
  )
}

const nextMonth = (): void => {
  currentDate.value = new Date(
    currentDate.value.getFullYear(),
    currentDate.value.getMonth() + 1,
    1
  )
}

const selectDate = (day: CalendarDay): void => {
  if (day.isDisabled) return
  emit('select', day.fullDate)
}

const selectToday = (): void => {
  const today = new Date()
  if (!isDisabled(today)) {
    emit('select', today)
  }
}

const openMonthPicker = (): void => {
  isMonthPickerOpen.value = true
}

// === Watchers ===
watch(
  () => props.isOpen,
  (val: boolean) => {
    if (val) {
      currentDate.value = props.selectedDate 
        ? new Date(props.selectedDate) 
        : new Date()
    }
  }
)
</script>

<style scoped>
/* === Контейнер календаря (T-Bank style) === */
.mini-calendar {
  background: var(--t-gray-bg, #F6F7F8);
  border-radius: 20px;
  padding: 20px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
  border: 1px solid #E2E8F0;
  width: 100%;
  max-width: 320px;
  animation: slideDown 0.2s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* === Шапка календаря === */
.calendar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 8px;
}

.cal-nav-btn {
  width: 40px;
  height: 40px;
  border: 1px solid #E2E8F0;
  background: var(--t-white, #FFFFFF);
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--t-black, #000000);
  transition: all 0.2s ease;
}

.cal-nav-btn:hover {
  background: var(--t-yellow, #FFDD2D);
  border-color: var(--t-yellow, #FFDD2D);
  transform: scale(1.05);
}

.cal-month-btn {
  flex: 1;
  padding: 10px 16px;
  background: var(--t-white, #FFFFFF);
  border: 2px solid var(--t-yellow, #FFDD2D);
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.95rem;
  color: var(--t-black, #000000);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: var(--t-font-family, 'Inter', sans-serif);
}

.cal-month-btn:hover {
  background: rgba(255, 221, 45, 0.1);
  transform: scale(1.02);
}

/* === Дни недели === */
.calendar-weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
  margin-bottom: 12px;
}

.weekday {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 36px;
  font-weight: 600;
  font-size: 0.8rem;
  color: var(--t-gray-text, #9299A2);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* === Сетка дней === */
.calendar-days {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.day-btn {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid transparent;
  background: var(--t-white, #FFFFFF);
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.95rem;
  color: var(--t-black, #000000);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: var(--t-font-family, 'Inter', sans-serif);
}

.day-btn:hover:not(.other-month):not(.disabled) {
  background: rgba(255, 221, 45, 0.15);
  border-color: var(--t-yellow, #FFDD2D);
  transform: scale(1.05);
}

/* Дни других месяцев */
.other-month {
  color: var(--t-gray-text, #9299A2);
  opacity: 0.5;
}

.other-month:hover {
  background: var(--t-gray-bg, #F6F7F8);
  opacity: 0.8;
}

/* Сегодня */
.today {
  background: linear-gradient(135deg, var(--t-yellow, #FFDD2D), #F7D000);
  color: var(--t-black, #000000);
  font-weight: 700;
  border-color: var(--t-yellow, #FFDD2D);
  box-shadow: 0 2px 8px rgba(255, 221, 45, 0.3);
}

.today:hover {
  transform: scale(1.1);
  box-shadow: 0 4px 12px rgba(255, 221, 45, 0.4);
}

/* Выбранный день */
.selected {
  background: var(--t-yellow, #FFDD2D);
  color: var(--t-black, #000000);
  border-color: var(--t-yellow, #FFDD2D);
  font-weight: 700;
}

.selected:hover {
  transform: scale(1.1);
}

/* Отключённые дни */
.disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.disabled:hover {
  background: var(--t-white, #FFFFFF);
  transform: none;
}

/* === Кнопка "Сегодня" === */
.today-btn {
  width: 100%;
  margin-top: 16px;
  padding: 12px;
  background: var(--t-white, #FFFFFF);
  border: 2px solid #E2E8F0;
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--t-black, #000000);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: var(--t-font-family, 'Inter', sans-serif);
}

.today-btn:hover {
  border-color: var(--t-yellow, #FFDD2D);
  background: rgba(255, 221, 45, 0.1);
  transform: scale(1.02);
}

/* === Адаптив === */
@media (max-width: 480px) {
  .mini-calendar {
    padding: 16px;
    max-width: 100%;
  }
  
  .day-btn {
    font-size: 0.85rem;
    border-radius: 10px;
  }
  
  .weekday {
    font-size: 0.7rem;
    height: 32px;
  }
  
  .cal-nav-btn {
    width: 36px;
    height: 36px;
  }
  
  .cal-month-btn {
    font-size: 0.85rem;
    padding: 8px 12px;
  }
}

/* === Тёмная тема === */
@media (prefers-color-scheme: dark) {
  .mini-calendar {
    background: #1A1A1A;
    border-color: #2C2C2C;
  }
  
  .cal-nav-btn,
  .cal-month-btn,
  .day-btn,
  .today-btn {
    background: #000000;
    border-color: #2C2C2C;
    color: #FFFFFF;
  }
  
  .cal-nav-btn:hover,
  .today-btn:hover {
    background: #2C2C2C;
  }
  
  .day-btn:hover:not(.other-month):not(.disabled) {
    background: rgba(255, 221, 45, 0.2);
  }
  
  .other-month {
    color: #828282;
  }
  
  .today,
  .selected {
    background: var(--t-yellow, #FFDD2D);
    color: #000000;
  }
}
</style>