import { Chip } from "@mui/material";
import type { RiskLevel } from "@/lib/types";

const labels: Record<RiskLevel, string> = {
  low: "Rủi ro thấp",
  medium: "Rủi ro trung bình",
  high: "Rủi ro cao",
  very_high: "Rủi ro rất cao",
};

export function RiskChip({ level }: { level: RiskLevel }) {
  const color = level === "low" ? "success" : level === "medium" ? "info" : level === "high" ? "warning" : "error";
  return <Chip label={labels[level]} color={color} />;
}
