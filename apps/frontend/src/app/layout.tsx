import type { Metadata } from "next";
import { AppShell } from "@/components/AppShell";
import { AppProviders } from "@/providers/AppProviders";

export const metadata: Metadata = {
  title: "Hotel DSS",
  description: "Hệ hỗ trợ quyết định công suất phòng khách sạn",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="vi">
      <body>
        <AppProviders>
          <AppShell>{children}</AppShell>
        </AppProviders>
      </body>
    </html>
  );
}
