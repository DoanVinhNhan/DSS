"use client";

import { Alert, Box, Card, CardContent, CircularProgress, Stack, Typography } from "@mui/material";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export default function ModelsPage() {
  const query = useQuery({ queryKey: ["models"], queryFn: api.models });
  return <Stack spacing={3}><Box><Typography variant="h4">Danh mục mô hình</Typography><Typography color="text.secondary">Phiên bản, trạng thái và chỉ số của các artifact đang được sử dụng.</Typography></Box>{query.isLoading && <CircularProgress />}{query.isError && <Alert severity="error">{query.error.message}</Alert>}{query.data && <Card><CardContent><Box component="pre" sx={{ whiteSpace: "pre-wrap", fontSize: 14 }}>{JSON.stringify(query.data, null, 2)}</Box></CardContent></Card>}</Stack>;
}
