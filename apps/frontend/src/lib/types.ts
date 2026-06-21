export type RiskLevel = "low" | "medium" | "high" | "very_high";
export type OccupancyLevel = "low" | "medium" | "high" | "critical";

export interface BookingInput {
  hotel: "City Hotel" | "Resort Hotel";
  arrival_date: string;
  lead_time: number;
  stays_in_weekend_nights: number;
  stays_in_week_nights: number;
  adults: number;
  children: number;
  babies: number;
  meal: string;
  country: string;
  market_segment: string;
  distribution_channel: string;
  is_repeated_guest: number;
  previous_cancellations: number;
  previous_bookings_not_canceled: number;
  reserved_room_type: string;
  assigned_room_type?: string | null;
  booking_changes: number;
  deposit_type: string;
  agent?: number | null;
  company?: number | null;
  days_in_waiting_list: number;
  customer_type: string;
  adr: number;
  required_car_parking_spaces: number;
  total_of_special_requests: number;
}

export interface ModelTrace {
  name: string;
  version: string;
  artifact_sha256?: string | null;
  source: string;
}

export interface CancellationPrediction {
  cancel_probability: number;
  predicted_class: number;
  threshold: number;
  risk_level: RiskLevel;
  warnings: string[];
  model: ModelTrace;
}

export interface ForecastPoint {
  date: string;
  predicted_rooms: number;
  capacity: number;
  occupancy_rate: number;
  occupancy_level: OccupancyLevel;
}

export interface ForecastResponse {
  model_id: string;
  model: ModelTrace;
  training_end: string;
  start_date: string;
  horizon: number;
  experimental: boolean;
  points: ForecastPoint[];
}

export interface FullAnalysisResponse {
  booking: BookingInput;
  cancellation: CancellationPrediction;
  occupancy: ForecastResponse;
  max_occupancy_rate: number;
  max_occupancy_level: OccupancyLevel;
  critical_dates: string[];
  recommendation: {
    accept_booking: boolean;
    confirmation_channel: string;
    deposit_required: boolean;
    overbooking_policy: string;
    watchlist: boolean;
    reason_codes: string[];
    message: string;
  };
  trace: {
    request_id: string;
    created_at: string;
    decision_policy_version: string;
  };
}
