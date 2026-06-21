"use client";

import { Alert, Box, Grid, Stack, Typography } from "@mui/material";
import { useQuery } from "@tanstack/react-query";
import { StatusCard } from "@/components/StatusCard";
import { api } from "@/lib/api";

export default function DashboardPage() {
  const health = useQuery({ queryKey: ["health"], queryFn: api.health });
  const models = useQuery({ queryKey: ["models"], queryFn: api.models });
  return (
    <Stack spacing={3}>
      <Box><Typography variant="h4">Hệ hỗ trợ quyết định công suất phòng</Typography><Typography color="text.secondary">Dự đoán hủy, dự báo công suất và sinh khuyến nghị quản trị trong một luồng thống nhất.</Typography></Box>
      {health.isError && <Alert severity="error">Không kết nối được Backend API.</Alert>}
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 3 }}><StatusCard title="Backend" value={health.data?.status ?? "Đang kiểm tra"} status={health.data?.status ?? "loading"} /></Grid>
        <Grid size={{ xs: 12, md: 3 }}><StatusCard title="Mô hình hủy" value="Stacking Classifier" status="active" caption="ROC–AUC 0,9207" /></Grid>
        <Grid size={{ xs: 12, md: 3 }}><StatusCard title="Dự báo mặc định" value="SARIMA" status="active" caption="Huấn luyện đến 31/08/2017" /></Grid>
        <Grid size={{ xs: 12, md: 3 }}><StatusCard title="Mô hình cây" value="LightGBM · XGBoost" status="experimental" caption="Dự báo đệ quy" /></Grid>
      </Grid>
      <Alert severity="info">Sức chứa mặc định là 450 phòng và có thể thay đổi trong từng yêu cầu dự báo.</Alert>
    </Stack>
  );
}
