<template>
  <Teleport to="body">
    <div v-if="show" class="modal-overlay" @click="$emit('close')">
      <div class="modal-content detail-modal" @click.stop>
        
        <div class="modal-header">
          <div class="user-info-header">
            <div class="user-avatar">
              {{ getInitials(contributor?.participant_name) }}
            </div>
            <div>
              <h3>{{ contributor?.participant_name }}</h3>
              <p class="subtitle">История вкладов</p>
            </div>
          </div>
        </div>

        <div class="detail-body">
          <div v-if="payments.length === 0" class="empty-state">
            Пока нет записей о вкладах
          </div>

          <div v-for="payment in payments" :key="payment.id" class="payment-card">
              <div class="payment-main">
                <div class="payment-info">
                  <span class="payment-category">{{ payment.category }}</span>
                  <span class="payment-date">{{ formatDate(payment.created_at) }}</span>
                </div>
                <div class="payment-amount">
                  {{ formatCurrency(payment.amount) }}
                </div>
              </div>

              <div class="payment-comment" v-if="payment.comment">
                "{{ payment.comment }}"
              </div>

              <!-- Новый блок: кто должен вернуть -->
              <div v-if="payment.debtors && payment.debtors.length > 0" class="debt-breakdown">
                <div class="debt-title">кто должен вернуть:</div>
                <div v-for="debtor in payment.debtors" :key="debtor.id" class="debt-row">
                  <span class="debtor-name">
                    <span class="dot"></span> {{ debtor.name }}
                  </span>
                  <span class="debt-amount">{{ formatCurrency(debtor.amount) }}</span>
                </div>
              </div>

              <!-- Если платил только за себя — можно показать небольшую подсказку -->
              <div v-else class="self-payment">
                <span class="self-badge">Только за себя</span>
              </div>
          </div>
        </div>

        <div class="modal-footer">
          <button class="t-button t-button--secondary full-width" @click="$emit('close')">
            Закрыть
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed } from 'vue';

interface Props {
  show: boolean;
  contributor: any; // Тот, на кого кликнули
  allPayments: any[]; // Список всех Contribution из БД
  participants: any[]; // Список всех участников комнаты (для имен)
  formatCurrency: (v: number) => string;
}

const props = defineProps<Props>();
defineEmits(['close']);

const getInitials = (name: string) => {
  if (!name) return '?';
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
};

const formatDate = (dateStr: string) => {
  return new Date(dateStr).toLocaleDateString('ru-RU', { 
    day: 'numeric', month: 'short' 
  });
};

// Фильтруем и подготавливаем данные
const payments = computed(() => {
  if (!props.contributor || !props.allPayments || !props.participants) return [];

  return props.allPayments
    .filter(p => String(p.user_id) === String(props.contributor.participant_id))
    .map(p => {
      const beneficiaryIds = p.beneficiary_ids || [];
      const totalBeneficiaries = beneficiaryIds.length || 1; // если пусто — только за себя

      const share = Number(p.amount) / totalBeneficiaries;

      // Формируем список тех, кто он должен вернуть (исключаем самого себя)
      const debtors = beneficiaryIds
        .filter((id: any) => String(id) !== String(props.contributor.participant_id)) // исключаем себя
        .map((id: any) => {
          const person = props.participants.find(part => String(part.id) === String(id));
          return {
            id,
            name: person ? person.name : 'Удалённый участник',
            amount: share
          };
        });

      return {
        ...p,
        share,
        debtors,                    // ← вот главный массив
        totalBeneficiaries
      };
    })
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
});
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2; 
  backdrop-filter: blur(4px);
}

.modal-content {
  background: white;
  padding: 20px;
  border-radius: 16px;
  max-width: 90%;
  width: 400px;
}

.detail-modal {
  max-width: 400px;
  width: 90%;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}

.user-info-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.debt-breakdown {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #eee;
}

.debt-title {
  font-size: 13px;
  color: #666;
  margin-bottom: 8px;
  font-weight: 500;
}

.debt-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 0;
  font-size: 14px;
}

.debt-amount {
  font-weight: 600;
  color: #F7D000;
}

.self-payment {
  margin-top: 8px;
  font-size: 13px;
  color: #888;
}

.user-avatar {
  width: 40px;
  height: 40px;
  background: #3b82f6;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.subtitle {
  font-size: 0.8rem;
  color: #666;
  padding-bottom: 1rem;
}

.detail-body {
  overflow-y: auto;
  padding: 16px;
  background: #f9fafb;
}

.payment-card {
  background: white;
  border-radius: 12px;
  padding: 12px;
  margin-bottom: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.payment-main {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.payment-info {
  display: flex;
  flex-direction: column;
}

.payment-category {
  font-weight: 600;
  color: #1f2937;
}

.payment-date {
  font-size: 0.75rem;
  color: #9ca3af;
}

.payment-amount {
  font-weight: 700;
  color: #10b981;
}

.payment-comment {
  font-style: italic;
  font-size: 0.85rem;
  color: #4b5563;
  margin-bottom: 8px;
  padding-left: 8px;
  border-left: 2px solid #e5e7eb;
}

.share-title {
  font-size: 0.7rem;
  text-transform: uppercase;
  color: #6b7280;
  margin-bottom: 6px;
  letter-spacing: 0.05em;
}

.share-row {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
  margin-bottom: 2px;
}

.ben-name {
  display: flex;
  align-items: center;
  gap: 5px;
}

.dot {
  width: 4px;
  height: 4px;
  background: #d1d5db;
  border-radius: 50%;
}

.full-width {
  width: 100%;
}
</style>