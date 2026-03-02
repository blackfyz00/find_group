// utils/colors.ts

export function generateDistinctColors(count: number): string[] {
  // Заранее подготовленная палитра (можно расширить)
  const palette = [
    '#3b82f6', // blue-500
    '#10b981', // emerald-500
    '#f59e0b', // amber-500
    '#ef4444', // red-500
    '#8b5cf6', // violet-500
    '#ec4899', // pink-500
    '#06b6d4', // cyan-500
    '#84cc16', // lime-500
  ];
  
  if (count <= palette.length) {
    return palette.slice(0, count);
  }
  
  // Если участников больше — генерируем дополнительные цвета
  const colors = [...palette];
  for (let i = palette.length; i < count; i++) {
    const hue = (i * 137) % 360; // Золотое сечение для равномерного распределения
    colors.push(`hsl(${hue}, 70%, 55%)`);
  }
  return colors;
}