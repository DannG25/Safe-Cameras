import { useState } from "react";
import SearchIcon from "@mui/icons-material/Search";
import RadarIcon from "@mui/icons-material/Radar";
import CircularProgress from "@mui/material/CircularProgress";
import WifiIcon from "@mui/icons-material/Wifi";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorOutlineIcon from "@mui/icons-material/ErrorOutline";
import RouterIcon from "@mui/icons-material/Router";

function CameraScanner({ darkMode = true }) {
  const [isScanning, setIsScanning] = useState(false);
  const [scanResult, setScanResult] = useState(null);

  const handleScan = () => {
    if (isScanning) return;

    setIsScanning(true);
    setScanResult(null);

    setTimeout(() => {
      const random = Math.random();

      if (random > 0.7) {
        setScanResult("success");
      } else if (random > 0.3) {
        setScanResult("no-cameras");
      } else {
        setScanResult("error");
      }

      setIsScanning(false);
    }, 2800);
  };

  const resultConfig = {
    success: {
      bg: "rgba(34,197,94,0.12)",
      border: "rgba(34,197,94,0.3)",
      color: "#22c55e",
      icon: <CheckCircleIcon sx={{ fontSize: 20 }} />,
      text: "¡Escaneo completado! Se encontraron nuevas cámaras.",
    },
    "no-cameras": {
      bg: "rgba(249,115,22,0.12)",
      border: "rgba(249,115,22,0.3)",
      color: "#f97316",
      icon: <RouterIcon sx={{ fontSize: 20 }} />,
      text: "No se detectaron cámaras nuevas en la red local.",
    },
    error: {
      bg: "rgba(239,68,68,0.12)",
      border: "rgba(239,68,68,0.3)",
      color: "#ef4444",
      icon: <ErrorOutlineIcon sx={{ fontSize: 20 }} />,
      text: "Error durante el escaneo. Verifica tu red e inténtalo de nuevo.",
    },
  };

  return (
    <div className="scanner-wrapper" style={{ width: "100%" }}>
      <div
        style={{
          background: darkMode ? "#1e293b" : "#ffffff",
          borderRadius: "16px",
          border: `1px solid ${darkMode ? "#334155" : "#e2e8f0"}`,
          padding: "32px",
          transition: "box-shadow 0.25s ease",
        }}
      >
        <div className="scanner-layout">
          <div className="scanner-info">
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: "12px",
                marginBottom: "10px",
              }}
            >
              <div
                style={{
                  width: "44px",
                  height: "44px",
                  borderRadius: "12px",
                  background: darkMode
                    ? "rgba(59,130,246,0.15)"
                    : "rgba(59,130,246,0.1)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                <RadarIcon sx={{ color: "#3b82f6", fontSize: 24 }} />
              </div>
              <h2
                style={{
                  margin: 0,
                  fontSize: "1.3rem",
                  fontWeight: 700,
                  color: darkMode ? "#f1f5f9" : "#0f172a",
                }}
              >
                Escáner de cámaras
              </h2>
            </div>

            <p
              style={{
                margin: 0,
                fontSize: "0.9rem",
                color: darkMode ? "#94a3b8" : "#64748b",
                lineHeight: 1.6,
              }}
            >
              Escanea tu red local para detectar cámaras IP disponibles y
              agregarlas automáticamente al sistema.
            </p>
          </div>

          <div className="scanner-action">
            <button
              onClick={handleScan}
              disabled={isScanning}
              className="scan-btn"
              style={{
                padding: "14px 32px",
                fontSize: "0.95rem",
                fontWeight: 600,
                color: "white",
                background: isScanning
                  ? darkMode
                    ? "#334155"
                    : "#94a3b8"
                  : "#3b82f6",
                border: "none",
                borderRadius: "12px",
                cursor: isScanning ? "wait" : "pointer",
                display: "flex",
                alignItems: "center",
                gap: "10px",
                whiteSpace: "nowrap",
                transition: "all 0.2s ease",
                minWidth: "200px",
                justifyContent: "center",
              }}
              onMouseEnter={(e) => {
                if (!isScanning)
                  e.currentTarget.style.background = "#2563eb";
              }}
              onMouseLeave={(e) => {
                if (!isScanning)
                  e.currentTarget.style.background = "#3b82f6";
              }}
            >
              {isScanning ? (
                <>
                  <div
                    style={{
                      position: "relative",
                      width: 24,
                      height: 24,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <RadarIcon
                      sx={{
                        fontSize: 28,
                        animation: "radar-pulse 2s infinite ease-in-out",
                      }}
                    />
                    <CircularProgress
                      size={32}
                      thickness={4}
                      sx={{
                        position: "absolute",
                        color: "#60a5fa",
                        animation: "spin 1.4s linear infinite",
                      }}
                    />
                  </div>
                  <span>Buscando cámaras...</span>
                </>
              ) : (
                <>
                  <SearchIcon />
                  <span>Buscar cámaras</span>
                </>
              )}
            </button>
          </div>
        </div>

        {scanResult && (
          <div
            className="scan-result"
            style={{
              marginTop: "24px",
              padding: "14px 20px",
              borderRadius: "10px",
              background: resultConfig[scanResult].bg,
              border: `1px solid ${resultConfig[scanResult].border}`,
              color: resultConfig[scanResult].color,
              fontSize: "0.9rem",
              fontWeight: 500,
              display: "flex",
              alignItems: "center",
              gap: "10px",
            }}
          >
            {resultConfig[scanResult].icon}
            <span>{resultConfig[scanResult].text}</span>
          </div>
        )}
      </div>

      <style jsx>{`
        .scanner-wrapper {
          width: 100%;
        }

        .scanner-layout {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 24px;
        }

        .scanner-info {
          flex: 1;
          min-width: 0;
        }

        .scanner-action {
          flex-shrink: 0;
        }

        @media (max-width: 640px) {
          .scanner-layout {
            flex-direction: column;
            align-items: stretch;
            text-align: center;
          }

          .scanner-info {
            text-align: center;
          }

          .scanner-info > div:first-child {
            justify-content: center;
          }

          .scanner-action {
            display: flex;
            justify-content: center;
          }
        }

        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }

        @keyframes radar-pulse {
          0%, 100% { opacity: 0.4; transform: scale(0.8); }
          50% { opacity: 1; transform: scale(1.15); }
        }

        .scan-result {
          animation: fadeIn 0.4s ease-out;
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>
    </div>
  );
}

export default CameraScanner;
