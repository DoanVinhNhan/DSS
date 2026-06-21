"use client";

import { Alert, Box, Button, Card, CardContent, Grid, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { ForecastChart } from "@/components/ForecastChart";
import { api } from "@/lib/api";

export default function OccupancyPage() {
  const [modelId, setModelId] = useState("sarima");
  const [startDate, setStartDate] = useState("2017-09-01");
  const [horizon, setHorizon] = useState(30);
  const [capacity, setCapacity] = useState(450);
  const mutation = useMutation({ mutationFn: () => api.forecast({ model_id: modelId, start_date: startDate, horizon, capacity }) });
  return (
    <Stack spacing={3}>
      <Box><Typography variant="h4">Dự báo công suất phòng</Typography><Typography color="text.secondary">SARIMA là mô hình live mặc định; mô hình cây được đánh dấu thử nghiệm.</Typography></Box>
      <Card><CardContent><Grid container spacing={2}><Grid size={{ xs: 12, md: 3 }}><TextField select fullWidth label="Mô hình" value={modelId} onChange={(e) => setModelId(e.target.value)}><MenuItem value="sarima">SARIMA</MenuItem><MenuItem value="lightgbm">LightGBM (thử nghiệm)</MenuItem><MenuItem value="xgboost">XGBoost (thử nghiệm)</MenuItem></TextField></Grid><Grid size={{ xs: 12, md: 3 }}><TextField type="date" fullWidth label="Ngày bắt đầu" value={startDate} onChange={(e) => setStartDate(e.target.value)} slotProps={{ inputLabel: { shrink: true } }} /></Grid><Grid size={{ xs: 12, md: 2 }}><TextField type="number" fullWidth label="Số ngày" value={horizon} onChange={(e) => setHorizon(Number(e.target.value))} /></Grid><Grid size={{ xs: 12, md: 2 }}><TextField type="number" fullWidth label="Sức chứa" value={capacity} onChange={(e) => setCapacity(Number(e.target.value))} /></Grid><Grid size={{ xs: 12, md: 2 }}><Button variant="contained" fullWidth sx={{ height: 56 }} onClick={() => mutation.mutate()} disabled={mutation.isPending}>Dự báo</Button></Grid></Grid></CardContent></Card>
      {mutation.isError && <Alert severity="error">{mutation.error.message}</Alert>}
      {mutation.data && <Card><CardContent><Stack spacing={2}><Typography variant="h5">{mutation.data.model_id.toUpperCase()} · {mutation.data.horizon} ngày</Typography>{mutation.data.experimental && <Alert severity="warning">Mô hình này đang ở trạng thái thử nghiệm.</Alert>}<ForecastChart points={mutation.data.points} /></Stack></CardContent></Card>}
    </Stack>
  );
}
