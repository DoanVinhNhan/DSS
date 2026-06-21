import { Card, CardContent, Chip, Stack, Typography } from "@mui/material";

export function StatusCard({ title, value, status = "active", caption }: { title: string; value: string; status?: string; caption?: string }) {
  const color = status === "active" || status === "ok" ? "success" : status === "experimental" ? "warning" : "default";
  return (
    <Card>
      <CardContent>
        <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center" }} spacing={2}>
          <Typography color="text.secondary" variant="body2">{title}</Typography>
          <Chip label={status} color={color as "success" | "warning" | "default"} size="small" />
        </Stack>
        <Typography variant="h5" sx={{ mt: 2 }}>{value}</Typography>
        {caption && <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{caption}</Typography>}
      </CardContent>
    </Card>
  );
}
