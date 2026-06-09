const themeTokens = (mode) => ({
  palette: {
    mode,
    primary: { main: "#3b82f6" },
    secondary: { main: "#a855f7" },
    success: { main: "#22c55e" },
    error: { main: "#ef4444" },
    warning: { main: "#f97316" },
    background: {
      default: mode === "dark" ? "#0f172a" : "#f8fafc",
      paper: mode === "dark" ? "#1e293b" : "#ffffff",
    },
    text: {
      primary: mode === "dark" ? "#f1f5f9" : "#0f172a",
      secondary: mode === "dark" ? "#94a3b8" : "#64748b",
    },
  },
  shape: { borderRadius: 16 },
  custom: {
    cardBg: mode === "dark" ? "#1e293b" : "#ffffff",
    cardBorder: mode === "dark" ? "#334155" : "#e2e8f0",
    textPrimary: mode === "dark" ? "#f1f5f9" : "#0f172a",
    textSecondary: mode === "dark" ? "#94a3b8" : "#64748b",
    sidebarBg: mode === "dark" ? "#1a1a1a" : "#f5f5f5",
    headerBg: mode === "dark" ? "#121212" : "#ffffff",
    headerShadow:
      mode === "dark"
        ? "0 2px 10px rgba(0,0,0,0.6)"
        : "0 2px 10px rgba(0,0,0,0.12)",
  },
});

export default themeTokens;
