"use client";

import ReactECharts from "echarts-for-react";
import type { ForecastPoint } from "@/lib/types";

export function ForecastChart({ points }: { points: ForecastPoint[] }) {
  const option = {
    tooltip: { trigger: "axis" },
    legend: { data: ["Phòng dự báo", "Sức chứa"] },
    xAxis: { type: "category", data: points.map((point) => point.date) },
    yAxis: { type: "value" },
    series: [
      { name: "Phòng dự báo", type: "line", smooth: true, data: points.map((point) => Number(point.predicted_rooms.toFixed(2))), areaStyle: {} },
      { name: "Sức chứa", type: "line", data: points.map((point) => point.capacity), lineStyle: { type: "dashed" } },
    ],
  };
  return <ReactECharts option={option} style={{ height: 420 }} />;
}
