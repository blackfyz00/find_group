<template>
    <div class="myBtn">
        <button @click = "$emit('openModal')">
            Tap to open modal <slot></slot>
        </button>
    </div>
</template>

<script setup>
    defineEmits(['openModal'])
</script>