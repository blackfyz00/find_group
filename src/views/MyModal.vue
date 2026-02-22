<template>
  <Teleport to="body">
    <div class="modal_oftw_btn">
      <slot>
        
      </slot> 
      <button @click="$emit('close')">Закрыть</button>
    </div>
  </Teleport>
</template>

<script setup>
// Принимаем параметр "открыто/закрыто"
defineProps(['isOpen']);
// Объявляем событие закрытия
defineEmits(['close']);
</script>

<style>
/* Серый полупрозрачный фон на весь экран */
.modal_overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0, 0, 0, 0.5); /* затемнение */
    display: flex;
    justify-content: center; /* центр по горизонтали */
    align-items: center;     /* центр по вертикали */
    z-index: 1000;           /* чтобы точно была сверху */
}

/* Само белое окошко */
.modal_oftw_btn {
    background: white;
    padding: 2rem;
    border-radius: 12px;     /* закругленные углы */
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2); /* мягкая тень */
    max-width: 400px;
    width: 90%;              /* чтобы не вылезала на мобилках */
    text-align: center;
    color: #333;             /* цвет текста */
}

/* Стили для кнопки внутри модалки */
.modal_oftw_btn button {
    margin-top: 20px;
    padding: 10px 20px;
    cursor: pointer;
    background-color: #42b883; /* «вушный» зеленый */
    color: white;
    border: none;
    border-radius: 6px;
}

</style>