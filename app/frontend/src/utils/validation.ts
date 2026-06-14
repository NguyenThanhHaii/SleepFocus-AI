import type { PredictionRequest } from '../types/api';

export type FieldValues = Record<string, string>;

const numericFields = new Set([
  'age',
  'bmi',
  'sleep_duration_hrs',
  'sleep_latency_mins',
  'wake_episodes_per_night',
  'caffeine_mg_before_bed',
  'alcohol_units_before_bed',
  'screen_time_before_bed_mins',
  'steps_that_day',
  'nap_duration_mins',
  'stress_score',
  'work_hours_that_day',
  'heart_rate_resting_bpm',
  'room_temperature_celsius',
  'weekend_sleep_diff_hrs',
]);

const binaryFields = new Set(['exercise_day', 'sleep_aid_used', 'shift_work']);

export type ClientValidationResult = {
  isValid: boolean;
  errors: Record<string, string>;
};

export function buildPayload(values: FieldValues): PredictionRequest {
  const payload: Record<string, unknown> = {};

  for (const [key, raw] of Object.entries(values)) {
    const value = raw.trim();
    if (value === '') continue;

    if (numericFields.has(key)) {
      payload[key] = Number(value);
    } else if (binaryFields.has(key)) {
      payload[key] = Number(value) as 0 | 1;
    } else {
      payload[key] = value;
    }
  }

  return payload as PredictionRequest;
}

export function validateClientSide(values: FieldValues): ClientValidationResult {
  const errors: Record<string, string> = {};

  const sleepDuration = Number(values.sleep_duration_hrs);
  if (!values.sleep_duration_hrs.trim()) {
    errors.sleep_duration_hrs = 'Required';
  } else if (Number.isNaN(sleepDuration) || sleepDuration < 0 || sleepDuration > 14) {
    errors.sleep_duration_hrs = 'Must be between 0 and 14';
  }

  if (!values.exercise_day.trim()) {
    errors.exercise_day = 'Required';
  } else if (!['0', '1'].includes(values.exercise_day)) {
    errors.exercise_day = 'Must be 0 or 1';
  }

  const stress = Number(values.stress_score);
  if (!values.stress_score.trim()) {
    errors.stress_score = 'Required';
  } else if (Number.isNaN(stress) || stress < 0 || stress > 10) {
    errors.stress_score = 'Must be between 0 and 10';
  }

  return {
    isValid: Object.keys(errors).length === 0,
    errors,
  };
}
