"use client";

import { Alert, Box, Card, CardContent, LinearProgress, Stack, Typography } from "@mui/material";
import { useMutation } from "@tanstack/react-query";
import { BookingForm } from "@/components/BookingForm";
import { RiskChip } from "@/components/RiskChip";
import { api } from "@/lib/api";
import type { BookingInput } from "@/lib/types";

export default function CancellationPage() {
  const mutation = useMutation({ mutationFn: (booking: BookingInput) => api.predictCancellation(booking) });
  return (
    <Stack spacing={3}>
      <Box><Typography variant="h4">Dự đoán khả năng hủy booking</Typography><Typography color="text.secondary">Nhập dữ liệu nghiệp vụ; hệ thống tự tạo 33 đặc trưng đúng với pipeline huấn luyện.</Typography></Box>
      <Card><CardContent><BookingForm onSubmit={(value) => mutation.mutate(value)} submitLabel="Dự đoán hủy" loading={mutation.isPending} /></CardContent></Card>
      {mutation.isError && <Alert severity="error">{mutation.error.message}</Alert>}
      {mutation.data && <Card><CardContent><Stack spacing={2}><Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center" }}><Typography variant="h5">Xác suất hủy {(mutation.data.cancel_probability * 100).toFixed(1)}%</Typography><RiskChip level={mutation.data.risk_level} /></Stack><LinearProgress variant="determinate" value={mutation.data.cancel_probability * 100} color={mutation.data.predicted_class ? "error" : "success"} sx={{ height: 12, borderRadius: 8 }} /><Typography>Ngưỡng vận hành: {(mutation.data.threshold * 100).toFixed(0)}%</Typography><Typography color="text.secondary">Model: {mutation.data.model.version}</Typography>{mutation.data.warnings.map((warning) => <Alert key={warning} severity="warning">{warning}</Alert>)}</Stack></CardContent></Card>}
    </Stack>
  );
}
