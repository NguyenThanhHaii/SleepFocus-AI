export type Language = 'vi' | 'en';
export type PerformanceBand = 'low' | 'moderate' | 'good' | 'high';
export type InputQuality = 'high' | 'medium' | 'low';
export type ContributionDirection = 'increases_prediction' | 'decreases_prediction';

export type PredictionRequest = {
  age?: number;
  gender?: 'Male' | 'Female' | 'Other';
  occupation?: string;
  bmi?: number;
  sleep_duration_hrs: number;
  sleep_latency_mins?: number;
  wake_episodes_per_night?: number;
  caffeine_mg_before_bed?: number;
  alcohol_units_before_bed?: number;
  screen_time_before_bed_mins?: number;
  exercise_day: 0 | 1;
  steps_that_day?: number;
  nap_duration_mins?: number;
  stress_score: number;
  work_hours_that_day?: number;
  chronotype?: 'Morning' | 'Neutral' | 'Evening';
  mental_health_condition?: 'Healthy' | 'Anxiety' | 'Depression' | 'Both';
  heart_rate_resting_bpm?: number;
  sleep_aid_used?: 0 | 1;
  shift_work?: 0 | 1;
  room_temperature_celsius?: number;
  weekend_sleep_diff_hrs?: number;
  season?: 'Spring' | 'Summer' | 'Autumn' | 'Winter';
  day_type?: 'Weekday' | 'Weekend';
};

export type EstimatedScoreRange = {
  lower: number;
  upper: number;
};

export type PredictionResponse = {
  prediction_id: string;
  predicted_cognitive_performance_score: number;
  performance_band: PerformanceBand;
  model_role: string;
  scenario: string;
  model_family: string;
  input_feature_count: number;
  missing_input_count: number;
  missing_inputs: string[];
  input_quality: InputQuality;
  warnings: string[];
  disclaimer: string;
  estimated_error_mae: number;
  estimated_score_range: EstimatedScoreRange;
  uncertainty_note: string;
};

export type FactorContribution = {
  feature: string;
  display_name: string;
  contribution: number;
  direction: ContributionDirection;
};

export type ExplanationResponse = PredictionResponse & {
  explanation_method: string;
  top_positive_factors: FactorContribution[];
  top_negative_factors: FactorContribution[];
  explanation_note: string;
};

export type HealthResponse = {
  status: string;
  service: string;
  model_loaded: boolean;
  model_role: string;
  scenario: string;
  version: string;
  load_error?: string | null;
};

export type ModelInfoResponse = {
  project: string;
  target: string;
  model_role: string;
  scenario: string;
  model_family: string;
  model_artifact: string;
  metrics: {
    test_mae: number;
    test_rmse: number;
    test_r2: number;
  };
  feature_policy: {
    excluded_from_deployment: string[];
    reason: string;
  };
  input_features: string[];
  required_fields: string[];
  optional_fields: string[];
  limitations: string[];
};

export type ApiErrorDetail = {
  field: string;
  issue: string;
  type?: string;
};

export type ApiErrorResponse = {
  error?: {
    code: string;
    message: string;
    details?: ApiErrorDetail[];
  };
  detail?: unknown;
};
