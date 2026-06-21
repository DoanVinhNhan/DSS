import type { BookingInput, CancellationPrediction, ForecastResponse, FullAnalysisResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(payload.detail ?? "Yêu cầu thất bại");
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string; details: Record<string, string> }>("/health"),
  models: () => request<Record<string, unknown>>("/models"),
  predictCancellation: (booking: BookingInput) =>
    request<CancellationPrediction>("/cancellations/predict", {
      method: "POST",
      body: JSON.stringify(booking),
    }),
  forecast: (payload: { model_id: string; start_date?: string; horizon: number; capacity: number; mode?: string }) =>
    request<ForecastResponse>("/occupancy/forecast", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  fullAnalysis: (booking: BookingInput, forecastModel: string, capacity: number) =>
    request<FullAnalysisResponse>("/decisions/full-analysis", {
      method: "POST",
      body: JSON.stringify({ booking, forecast_model: forecastModel, capacity }),
    }),
};
