"use client";

import AssessmentOutlined from "@mui/icons-material/AssessmentOutlined";
import BedOutlined from "@mui/icons-material/BedOutlined";
import DashboardOutlined from "@mui/icons-material/DashboardOutlined";
import InsightsOutlined from "@mui/icons-material/InsightsOutlined";
import ModelTrainingOutlined from "@mui/icons-material/ModelTrainingOutlined";
import {
  AppBar,
  Box,
  Container,
  Drawer,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Typography,
} from "@mui/material";
import Link from "next/link";
import { usePathname } from "next/navigation";

const drawerWidth = 250;
const items = [
  { href: "/", label: "Tổng quan", icon: <DashboardOutlined /> },
  { href: "/cancellation", label: "Dự đoán hủy", icon: <BedOutlined /> },
  { href: "/occupancy", label: "Dự báo công suất", icon: <InsightsOutlined /> },
  { href: "/decision-support", label: "Khuyến nghị DSS", icon: <AssessmentOutlined /> },
  { href: "/models", label: "Mô hình", icon: <ModelTrainingOutlined /> },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <Box sx={{ display: "flex", minHeight: "100vh" }}>
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          <Typography variant="h6" noWrap>Hotel DSS · HUST</Typography>
        </Toolbar>
      </AppBar>
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: { width: drawerWidth, boxSizing: "border-box" },
        }}
      >
        <Toolbar />
        <Box sx={{ overflow: "auto", p: 1 }}>
          <List>
            {items.map((item) => (
              <ListItemButton
                key={item.href}
                component={Link}
                href={item.href}
                selected={pathname === item.href}
                sx={{ borderRadius: 2, mb: 0.5 }}
              >
                <ListItemIcon>{item.icon}</ListItemIcon>
                <ListItemText primary={item.label} />
              </ListItemButton>
            ))}
          </List>
        </Box>
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, minWidth: 0 }}>
        <Toolbar />
        <Container maxWidth="xl" sx={{ py: 4 }}>{children}</Container>
      </Box>
    </Box>
  );
}
