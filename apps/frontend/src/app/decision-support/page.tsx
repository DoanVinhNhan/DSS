"use client";

import { Alert, Box, Card, CardContent, Chip, Grid, Stack, Typography } from "@mui/material";
import { useMutation } from "@tanstack/react-query";
import { BookingForm } from "@/components/BookingForm";
import { ForecastChart } from "@/components/ForecastChart";
import { RiskChip } from "@/components/RiskChip";
import { api } from "@/lib/api";
import type { BookingInput } from "@/lib/types";

export default function DecisionSupportPage() {
  const mutation = useMutation({ mutationFn: (booking: BookingInput) => api.fullAnalysis(booking, "sarima", 450) });
  const result = mutation.data;
  return (
    <Stack spacing={3}>
      <Box><Typography variant="h4">Khuyến nghị DSS</Typography><Typography color="text.secondary">Kết hợp xác suất hủy và mức lấp đầy trong toàn bộ thời gian lưu trú.</Typography></Box>
      <Card><CardContent><BookingForm onSubmit={(value) => mutation.mutate(value)} submitLabel="Chạy phân tích đầy đủ" loading={mutation.isPending} /></CardContent></Card>
      {mutation.isError && <Alert severity="error">{mutation.error.message}</Alert>}
      {result && <><Grid container spacing={3}><Grid size={{ xs: 12, md: 4 }}><Card><CardContent><Stack spacing={2}><Typography variant="h6">Rủi ro hủy</Typography><Typography variant="h4">{(result.cancellation.cancel_probability * 100).toFixed(1)}%</Typography><RiskChip level={result.cancellation.risk_level} /></Stack></CardContent></Card></Grid><Grid size={{ xs: 12, md: 4 }}><Card><CardContent><Stack spacing={2}><Typography variant="h6">Lấp đầy cao nhất</Typography><Typography variant="h4">{(result.max_occupancy_rate * 100).toFixed(1)}%</Typography><Chip label={result.max_occupancy_level} color={result.max_occupancy_level === "critical" ? "error" : "warning"} /></Stack></CardContent></Card></Grid><Grid size={{ xs: 12, md: 4 }}><Card><CardContent><Stack spacing={2}><Typography variant="h6">Quyết định</Typography><Typography variant="h4">{result.recommendation.accept_booking ? "Chấp nhận" : "Hạn chế / từ chối"}</Typography><Chip label={`Policy ${result.trace.decision_policy_version}`} /></Stack></CardContent></Card></Grid></Grid><Card><CardContent><Stack spacing={2}><Typography variant="h5">Khuyến nghị quản trị</Typography><Alert severity={result.recommendation.accept_booking ? "success" : "warning"}>{result.recommendation.message}</Alert><Grid container spacing={2}><Grid size={{ xs: 12, md: 3 }}><Typography color="text.secondary">Xác nhận</Typography><Typography>{result.recommendation.confirmation_channel}</Typography></Grid><Grid size={{ xs: 12, md: 3 }}><Typography color="text.secondary">Đặt cọc</Typography><Typography>{result.recommendation.deposit_required ? "Bắt buộc" : "Không bắt buộc"}</Typography></Grid><Grid size={{ xs: 12, md: 3 }}><Typography color="text.secondary">Overbooking</Typography><Typography>{result.recommendation.overbooking_policy}</Typography></Grid><Grid size={{ xs: 12, md: 3 }}><Typography color="text.secondary">Theo dõi</Typography><Typography>{result.recommendation.watchlist ? "Có" : "Không"}</Typography></Grid></Grid><ForecastChart points={result.occupancy.points} /><Typography variant="caption">Request ID: {result.trace.request_id}</Typography></Stack></CardContent></Card></>}
    </Stack>
  );
}
