from __future__ import annotations

import pandas as pd

from .constants import BOOKING_MODEL_COLUMNS
from .schemas import BookingInput


def booking_to_feature_dict(booking: BookingInput) -> tuple[dict[str, object], list[str]]:
    arrival = booking.arrival_date
    total_nights = booking.stays_in_weekend_nights + booking.stays_in_week_nights
    total_guests = booking.adults + booking.children + booking.babies
    warnings: list[str] = []

    assigned_room_type = booking.assigned_room_type
    if not assigned_room_type:
        assigned_room_type = booking.reserved_room_type
        warnings.append(
            "assigned_room_type chưa có tại thời điểm dự đoán; hệ thống tạm dùng reserved_room_type."
        )

    feature = {
        "hotel": booking.hotel,
        "lead_time": booking.lead_time,
        "arrival_date_year": arrival.year,
        "arrival_date_month": arrival.strftime("%B"),
        "arrival_date_week_number": int(arrival.isocalendar().week),
        "arrival_date_day_of_month": arrival.day,
        "stays_in_weekend_nights": booking.stays_in_weekend_nights,
        "stays_in_week_nights": booking.stays_in_week_nights,
        "adults": booking.adults,
        "children": float(booking.children),
        "babies": booking.babies,
        "meal": booking.meal,
        "country": booking.country.upper(),
        "market_segment": booking.market_segment,
        "distribution_channel": booking.distribution_channel,
        "is_repeated_guest": booking.is_repeated_guest,
        "previous_cancellations": booking.previous_cancellations,
        "previous_bookings_not_canceled": booking.previous_bookings_not_canceled,
        "reserved_room_type": booking.reserved_room_type,
        "assigned_room_type": assigned_room_type,
        "booking_changes": booking.booking_changes,
        "deposit_type": booking.deposit_type,
        "agent": 0.0 if booking.agent is None else float(booking.agent),
        "company": 0.0 if booking.company is None else float(booking.company),
        "days_in_waiting_list": booking.days_in_waiting_list,
        "customer_type": booking.customer_type,
        "adr": float(booking.adr),
        "required_car_parking_spaces": booking.required_car_parking_spaces,
        "total_of_special_requests": booking.total_of_special_requests,
        "total_nights": total_nights,
        "total_guests": total_guests,
        "is_family": int((booking.children + booking.babies) > 0),
        "arrival_date_month_num": arrival.month,
    }

    missing = [column for column in BOOKING_MODEL_COLUMNS if column not in feature]
    if missing:
        raise RuntimeError(f"Thiếu đặc trưng mô hình: {missing}")
    return feature, warnings


def bookings_to_frame(bookings: list[BookingInput]) -> tuple[pd.DataFrame, list[list[str]]]:
    rows: list[dict[str, object]] = []
    warnings: list[list[str]] = []
    for booking in bookings:
        row, row_warnings = booking_to_feature_dict(booking)
        rows.append(row)
        warnings.append(row_warnings)
    return pd.DataFrame(rows, columns=BOOKING_MODEL_COLUMNS), warnings
