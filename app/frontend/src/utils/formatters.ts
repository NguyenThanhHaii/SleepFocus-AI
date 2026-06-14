import type { InputQuality, Language, PerformanceBand } from '../types/api';

export function formatScore(value: number): string {
  return value.toFixed(2);
}

export function formatMetric(value: number): string {
  return value.toFixed(2);
}

export function formatR2(value: number): string {
  return value.toFixed(3);
}

export function formatContribution(value: number): string {
  const prefix = value > 0 ? '+' : '';
  return `${prefix}${value.toFixed(2)}`;
}

export function bandLabel(band: PerformanceBand, language: Language): string {
  const labels = {
    vi: {
      low: 'Thấp',
      moderate: 'Trung bình',
      good: 'Tốt',
      high: 'Cao',
    },
    en: {
      low: 'Low',
      moderate: 'Moderate',
      good: 'Good',
      high: 'High',
    },
  } as const;

  return labels[language][band];
}

export function qualityLabel(quality: InputQuality, language: Language): string {
  const labels = {
    vi: {
      high: 'Cao',
      medium: 'Trung bình',
      low: 'Thấp',
    },
    en: {
      high: 'High',
      medium: 'Medium',
      low: 'Low',
    },
  } as const;

  return labels[language][quality];
}

export function normalizeFeatureLabel(value: string): string {
  return value.replaceAll('_', ' ').replace(/\b\w/g, (match) => match.toUpperCase());
}
