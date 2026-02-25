<template>
<div class="main-footer to_bottom bordering">
    <nav class="nav-container">
        <button class="t-button circling" title="Настройки">⚙️</button>
        <button class="t-button circling" title="Создать">➕</button>
        <button v-if="!isHomePath" class="t-button circling" title="Домой">🏠</button>

    </nav>
</div>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router';
import { computed } from 'vue';

const route = useRoute();
const isHomePath = computed(() => route.path === '/');
</script>

<style scoped>

</style>