import type {
  ApiErrorResponse,
  ExplanationResponse,
  HealthResponse,
  ModelInfoResponse,
  PredictionRequest,
  PredictionResponse,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

async function requestJson<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options?.headers ?? {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const apiError = data as ApiErrorResponse | null;
    const message =
      apiError?.error?.message ||
      (typeof apiError?.detail === 'string' ? apiError.detail : undefined) ||
      `Request failed with status ${response.status}`;
    const error = new Error(message) as Error & { status?: number; payload?: ApiErrorResponse | null };
    error.status = response.status;
    error.payload = apiError;
    throw error;
  }

  return data as T;
}

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>('/health');
}

export function getModelInfo(): Promise<ModelInfoResponse> {
  return requestJson<ModelInfoResponse>('/model-info');
}

export function predict(payload: PredictionRequest): Promise<PredictionResponse> {
  return requestJson<PredictionResponse>('/predict', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function explain(payload: PredictionRequest): Promise<ExplanationResponse> {
  return requestJson<ExplanationResponse>('/explain', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
