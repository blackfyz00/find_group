у// src/utils/circle.ts
import { computed, type Ref, type ComputedRef } from 'vue';
import type { Contribution } from '@/types/budget';

export function useDonutChart(contributions: Ref<Contribution[]> | ComputedRef<Contribution[]>) {
  const cx = 200;
  const cy = 200;
  const r = 150;

  const polarToCartesian = (angleDeg: number) => {
    const angleRad = ((angleDeg - 90) * Math.PI) / 180;
    return {
      x: cx + r * Math.cos(angleRad),
      y: cy + r * Math.sin(angleRad)
    };
  };

  const describeArc = (start: number, end: number) => {
    const s = polarToCartesian(end);
    const e = polarToCartesian(start);
    const largeArc = end - start <= 180 ? "0" : "1";
    return `M ${s.x} ${s.y} A ${r} ${r} 0 ${largeArc} 0 ${e.x} ${e.y} L ${cx} ${cy} Z`;
  };

  // Возвращаем computed, который зависит от входного ref
  return computed(() => {
    const list = contributions.value;
    if (!list.length) return [];
    
    let currentAngle = -90;
    
    return list.map((contrib) => {
      const angle = (contrib.percentage / 100) * 360;
      const start = currentAngle;
      const end = currentAngle + angle;
      currentAngle = end;
      
      return {
        contribution: contrib,
        path: describeArc(start, end),
        startAngle: start,
        endAngle: end
      };
    });
  });
}