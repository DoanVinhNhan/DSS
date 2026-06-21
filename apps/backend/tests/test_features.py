from datetime import date

from dss_core.booking_features import bookings_to_frame
from dss_core.constants import BOOKING_MODEL_COLUMNS
from dss_core.schemas import BookingInput


def test_booking_feature_contract():
    booking = BookingInput(arrival_date=date(2017, 9, 10))
    frame, warnings = bookings_to_frame([booking])
    assert list(frame.columns) == BOOKING_MODEL_COLUMNS
    assert frame.loc[0, "total_nights"] == 3
    assert frame.loc[0, "arrival_date_month"] == "September"
    assert warnings[0]
