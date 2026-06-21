"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Button, Grid, MenuItem, TextField } from "@mui/material";
import { Controller, useForm } from "react-hook-form";
import { z } from "zod";
import type { BookingInput } from "@/lib/types";

const schema = z.object({
  hotel: z.enum(["City Hotel", "Resort Hotel"]),
  arrival_date: z.string().min(1),
  lead_time: z.coerce.number().int().min(0),
  stays_in_weekend_nights: z.coerce.number().int().min(0),
  stays_in_week_nights: z.coerce.number().int().min(0),
  adults: z.coerce.number().int().min(0),
  children: z.coerce.number().min(0),
  babies: z.coerce.number().int().min(0),
  meal: z.string(), country: z.string(), market_segment: z.string(), distribution_channel: z.string(),
  is_repeated_guest: z.coerce.number().int().min(0).max(1),
  previous_cancellations: z.coerce.number().int().min(0),
  previous_bookings_not_canceled: z.coerce.number().int().min(0),
  reserved_room_type: z.string(), assigned_room_type: z.string().nullable().optional(),
  booking_changes: z.coerce.number().int().min(0), deposit_type: z.string(),
  agent: z.coerce.number().nullable().optional(), company: z.coerce.number().nullable().optional(),
  days_in_waiting_list: z.coerce.number().int().min(0), customer_type: z.string(),
  adr: z.coerce.number().min(0), required_car_parking_spaces: z.coerce.number().int().min(0),
  total_of_special_requests: z.coerce.number().int().min(0),
}).refine((value) => value.adults + value.children + value.babies > 0, { message: "Phải có ít nhất một khách", path: ["adults"] })
  .refine((value) => value.stays_in_weekend_nights + value.stays_in_week_nights > 0, { message: "Phải có ít nhất một đêm", path: ["stays_in_week_nights"] });

const defaults: BookingInput = {
  hotel: "City Hotel", arrival_date: "2017-09-10", lead_time: 90,
  stays_in_weekend_nights: 1, stays_in_week_nights: 2, adults: 2, children: 0, babies: 0,
  meal: "BB", country: "PRT", market_segment: "Online TA", distribution_channel: "TA/TO",
  is_repeated_guest: 0, previous_cancellations: 0, previous_bookings_not_canceled: 0,
  reserved_room_type: "A", assigned_room_type: "A", booking_changes: 0, deposit_type: "No Deposit",
  agent: 9, company: null, days_in_waiting_list: 0, customer_type: "Transient", adr: 120,
  required_car_parking_spaces: 0, total_of_special_requests: 1,
};

const field = (name: keyof BookingInput, label: string, type = "text") => ({ name, label, type });
const numericFields = [
  field("lead_time", "Lead time", "number"), field("stays_in_weekend_nights", "Đêm cuối tuần", "number"),
  field("stays_in_week_nights", "Đêm ngày thường", "number"), field("adults", "Người lớn", "number"),
  field("children", "Trẻ em", "number"), field("babies", "Em bé", "number"),
  field("previous_cancellations", "Số lần hủy trước", "number"), field("previous_bookings_not_canceled", "Booking trước không hủy", "number"),
  field("booking_changes", "Số lần thay đổi", "number"), field("days_in_waiting_list", "Ngày chờ", "number"),
  field("adr", "ADR (€)", "number"), field("required_car_parking_spaces", "Chỗ đỗ xe", "number"),
  field("total_of_special_requests", "Yêu cầu đặc biệt", "number"),
];

export function BookingForm({ onSubmit, submitLabel = "Phân tích", loading = false }: { onSubmit: (value: BookingInput) => void; submitLabel?: string; loading?: boolean }) {
  const { control, handleSubmit } = useForm<BookingInput>({ resolver: zodResolver(schema) as never, defaultValues: defaults });
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <Grid container spacing={2}>
        <Grid size={{ xs: 12, md: 4 }}><Controller name="hotel" control={control} render={({ field }) => <TextField {...field} select fullWidth label="Loại khách sạn"><MenuItem value="City Hotel">City Hotel</MenuItem><MenuItem value="Resort Hotel">Resort Hotel</MenuItem></TextField>} /></Grid>
        <Grid size={{ xs: 12, md: 4 }}><Controller name="arrival_date" control={control} render={({ field }) => <TextField {...field} type="date" fullWidth label="Ngày nhận phòng" slotProps={{ inputLabel: { shrink: true } }} />} /></Grid>
        <Grid size={{ xs: 12, md: 4 }}><Controller name="country" control={control} render={({ field }) => <TextField {...field} fullWidth label="Quốc gia" />} /></Grid>
        {numericFields.map(({ name, label, type }) => <Grid key={name} size={{ xs: 12, sm: 6, md: 4 }}><Controller name={name} control={control} render={({ field, fieldState }) => <TextField {...field} value={field.value ?? ""} onChange={(e) => field.onChange(e.target.value)} type={type} fullWidth label={label} error={!!fieldState.error} helperText={fieldState.error?.message} />} /></Grid>)}
        {[field("meal", "Meal"), field("market_segment", "Market segment"), field("distribution_channel", "Distribution channel"), field("reserved_room_type", "Reserved room type"), field("assigned_room_type", "Assigned room type"), field("deposit_type", "Deposit type"), field("customer_type", "Customer type")].map(({ name, label }) => <Grid key={name} size={{ xs: 12, sm: 6, md: 4 }}><Controller name={name} control={control} render={({ field }) => <TextField {...field} value={field.value ?? ""} fullWidth label={label} />} /></Grid>)}
        <Grid size={{ xs: 12, md: 4 }}><Controller name="is_repeated_guest" control={control} render={({ field }) => <TextField {...field} select fullWidth label="Khách quay lại"><MenuItem value={0}>Không</MenuItem><MenuItem value={1}>Có</MenuItem></TextField>} /></Grid>
        <Grid size={{ xs: 12 }}><Button type="submit" variant="contained" size="large" disabled={loading}>{loading ? "Đang xử lý…" : submitLabel}</Button></Grid>
      </Grid>
    </form>
  );
}
