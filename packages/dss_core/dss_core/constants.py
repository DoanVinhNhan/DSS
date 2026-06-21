from __future__ import annotations

BOOKING_MODEL_COLUMNS = [
    "hotel",
    "lead_time",
    "arrival_date_year",
    "arrival_date_month",
    "arrival_date_week_number",
    "arrival_date_day_of_month",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "meal",
    "country",
    "market_segment",
    "distribution_channel",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "reserved_room_type",
    "assigned_room_type",
    "booking_changes",
    "deposit_type",
    "agent",
    "company",
    "days_in_waiting_list",
    "customer_type",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests",
    "total_nights",
    "total_guests",
    "is_family",
    "arrival_date_month_num",
]

TREE_FORECAST_COLUMNS = [
    "day_of_week",
    "day_of_month",
    "month",
    "is_weekend",
    "is_holiday",
    "lag_1",
    "lag_7",
]

RISK_THRESHOLDS_DEFAULT = {
    "medium": 0.50,
    "high": 0.65,
    "very_high": 0.79,
}

OCCUPANCY_THRESHOLDS_DEFAULT = {
    "medium": 0.60,
    "high": 0.85,
    "critical": 0.95,
}
