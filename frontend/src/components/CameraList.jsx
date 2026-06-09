import { useState } from "react";
import { useNavigate } from "react-router-dom";

import PlayCircleFilledIcon from "@mui/icons-material/PlayCircleFilled";
import VisibilityOffIcon from "@mui/icons-material/VisibilityOff";
import CircleIcon from "@mui/icons-material/Circle";
import FiberManualRecordIcon from "@mui/icons-material/FiberManualRecord";
import VideocamIcon from "@mui/icons-material/Videocam";

const STATUS_CONFIG = {
  connected: { color: "#22c55e", label: "En Línea" },
  disconnected: { color: "#f97316", label: "Desconectada" },
  recording: { color: "#ef4444", label: "Grabando" },
};

const FILTERS = [
  { key: "all", label: "Todas" },
  { key: "connected", label: "En Línea", color: "#22c55e" },
  { key: "disconnected", label: "Desconectadas", color: "#f97316" },
  { key: "recording", label: "Grabando", color: "#ef4444" },
];

function CameraList({ darkMode = true }) {
  const navigate = useNavigate();

  const [cameras] = useState([
    {
      id: "cam-001",
      name: "Entrada Principal",
      type: "IP Exterior 4MP IR",
      status: "connected",
      lastSeen: "en vivo ahora",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
    {
      id: "cam-002",
      name: "Patio Trasero",
      type: "Domo Interior 2K",
      status: "connected",
      lastSeen: "hace 38 seg",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
    {
      id: "cam-003",
      name: "Garaje Lateral",
      type: "Bullet 5MP ColorVu",
      status: "disconnected",
      lastSeen: "hace 14 horas",
    },
    {
      id: "cam-004",
      name: "Recepción Oficina",
      type: "PTZ 4K 25x Zoom",
      status: "recording",
      lastSeen: "grabando ahora",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
    {
      id: "cam-005",
      name: "Callejón Posterior",
      type: "PTZ 1080p Auto-track",
      status: "connected",
      lastSeen: "en vivo ahora",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
    {
      id: "cam-006",
      name: "Sótano",
      type: "Domo Térmico",
      status: "disconnected",
      lastSeen: "hace 2 días",
    },
    {
      id: "cam-007",
      name: "Azotea",
      type: "Bullet 8K Ultra HD",
      status: "recording",
      lastSeen: "grabando ahora",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
    {
      id: "cam-008",
      name: "Estacionamiento",
      type: "IP Exterior 4MP IR",
      status: "connected",
      lastSeen: "en vivo ahora",
      preview: "https://www.w3schools.com/html/mov_bbb.mp4",
    },
  ]);

  const [activeFilter, setActiveFilter] = useState("all");

  const filteredCameras =
    activeFilter === "all"
      ? cameras
      : cameras.filter((cam) => cam.status === activeFilter);

  const counts = {
    all: cameras.length,
    connected: cameras.filter((c) => c.status === "connected").length,
    disconnected: cameras.filter((c) => c.status === "disconnected").length,
    recording: cameras.filter((c) => c.status === "recording").length,
  };

  const handleViewLive = (cameraId) => {
    navigate(`/live/${cameraId}`);
  };

  return (
    <div className="camera-list-wrapper" style={{ width: "100%" }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "24px",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        <h2
          style={{
            margin: 0,
            fontSize: "1.5rem",
            fontWeight: 700,
            color: darkMode ? "#f1f5f9" : "#0f172a",
          }}
        >
          Cámaras
        </h2>
        <span
          style={{
            color: darkMode ? "#94a3b8" : "#64748b",
            fontSize: "0.9rem",
          }}
        >
          {filteredCameras.length} de {cameras.length}
        </span>
      </div>

      <div
        style={{
          display: "flex",
          gap: "8px",
          marginBottom: "28px",
          flexWrap: "wrap",
        }}
      >
        {FILTERS.map((f) => {
          const isActive = activeFilter === f.key;
          return (
            <button
              key={f.key}
              onClick={() => setActiveFilter(f.key)}
              style={{
                padding: "10px 20px",
                borderRadius: "12px",
                border: isActive
                  ? `2px solid ${f.color || "#3b82f6"}`
                  : `1px solid ${darkMode ? "#334155" : "#e2e8f0"}`,
                background: isActive
                  ? `${f.color || "#3b82f6"}18`
                  : "transparent",
                color: isActive
                  ? f.color || "#3b82f6"
                  : darkMode
                    ? "#94a3b8"
                    : "#64748b",
                fontWeight: isActive ? 600 : 400,
                fontSize: "0.9rem",
                cursor: "pointer",
                display: "flex",
                alignItems: "center",
                gap: "8px",
                transition: "all 0.2s ease",
              }}
              onMouseEnter={(e) => {
                if (!isActive)
                  e.currentTarget.style.background = darkMode
                    ? "#1e293b"
                    : "#f1f5f9";
              }}
              onMouseLeave={(e) => {
                if (!isActive) e.currentTarget.style.background = "transparent";
              }}
            >
              <span
                style={{
                  width: "8px",
                  height: "8px",
                  borderRadius: "50%",
                  background: f.color || "#3b82f6",
                  opacity: isActive ? 1 : 0.4,
                }}
              />
              {f.label}
              <span
                style={{
                  fontSize: "0.8rem",
                  opacity: 0.7,
                  fontWeight: isActive ? 500 : 400,
                }}
              >
                ({counts[f.key]})
              </span>
            </button>
          );
        })}
      </div>

      {filteredCameras.length === 0 ? (
        <div
          style={{
            textAlign: "center",
            padding: "60px 20px",
            color: darkMode ? "#64748b" : "#94a3b8",
            background: darkMode ? "#1e293b" : "#ffffff",
            borderRadius: "16px",
            border: `1px solid ${darkMode ? "#334155" : "#e2e8f0"}`,
          }}
        >
          <VideocamIcon
            sx={{ fontSize: 48, opacity: 0.3, marginBottom: "12px" }}
          />
          <div>No hay cámaras con este estado</div>
        </div>
      ) : (
        <div className="camera-grid">
          {filteredCameras.map((cam) => {
            const config =
              STATUS_CONFIG[cam.status] || STATUS_CONFIG.disconnected;
            const isConnected = cam.status !== "disconnected";

            return (
              <div
                key={cam.id}
                className="camera-card"
                style={{
                  background: darkMode ? "#1e293b" : "#ffffff",
                  borderRadius: "16px",
                  overflow: "hidden",
                  border: `1px solid ${darkMode ? "#334155" : "#e2e8f0"}`,
                  transition: "transform 0.25s ease, box-shadow 0.25s ease",
                  cursor: "pointer",
                  display: "flex",
                  flexDirection: "column",
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = "translateY(-4px)";
                  e.currentTarget.style.boxShadow = darkMode
                    ? "0 12px 32px rgba(0,0,0,0.4)"
                    : "0 12px 32px rgba(0,0,0,0.1)";
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = "translateY(0)";
                  e.currentTarget.style.boxShadow = "none";
                }}
              >
                <div
                  style={{
                    width: "100%",
                    height: "170px",
                    background: isConnected ? "#0a0a0a" : "#1a1a1a",
                    position: "relative",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                  }}
                >
                  {isConnected ? (
                    <video
                      src={cam.preview}
                      autoPlay
                      muted
                      loop
                      playsInline
                      style={{
                        width: "100%",
                        height: "100%",
                        objectFit: "cover",
                      }}
                    />
                  ) : (
                    <VisibilityOffIcon
                      sx={{ fontSize: 40, color: "#475569" }}
                    />
                  )}

                  {cam.status === "recording" && (
                    <div
                      style={{
                        position: "absolute",
                        top: "10px",
                        right: "10px",
                        background: "rgba(239,68,68,0.9)",
                        color: "white",
                        fontSize: "0.7rem",
                        fontWeight: 600,
                        padding: "4px 10px",
                        borderRadius: "20px",
                        display: "flex",
                        alignItems: "center",
                        gap: "5px",
                      }}
                    >
                      <FiberManualRecordIcon sx={{ fontSize: 10 }} />
                      REC
                    </div>
                  )}

                  <div
                    style={{
                      position: "absolute",
                      bottom: "8px",
                      left: "10px",
                      display: "flex",
                      alignItems: "center",
                      gap: "6px",
                      background: "rgba(0,0,0,0.6)",
                      padding: "3px 10px",
                      borderRadius: "20px",
                    }}
                  >
                    <CircleIcon sx={{ fontSize: 10, color: config.color }} />
                    <span
                      style={{
                        color: "white",
                        fontSize: "0.7rem",
                        fontWeight: 500,
                      }}
                    >
                      {config.label}
                    </span>
                  </div>
                </div>

                <div
                  style={{
                    padding: "16px",
                    display: "flex",
                    flexDirection: "column",
                    gap: "6px",
                    flex: 1,
                  }}
                >
                  <h3
                    style={{
                      margin: 0,
                      fontSize: "1rem",
                      fontWeight: 600,
                      color: darkMode ? "#f1f5f9" : "#0f172a",
                      whiteSpace: "nowrap",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                    }}
                  >
                    {cam.name}
                  </h3>

                  <div
                    style={{
                      fontSize: "0.8rem",
                      color: darkMode ? "#94a3b8" : "#64748b",
                      whiteSpace: "nowrap",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                    }}
                  >
                    {cam.type}
                  </div>

                  <div
                    style={{
                      fontSize: "0.75rem",
                      color: darkMode ? "#64748b" : "#94a3b8",
                      marginBottom: "4px",
                    }}
                  >
                    {cam.lastSeen}
                  </div>

                  <div style={{ marginTop: "auto", paddingTop: "8px" }}>
                    <button
                      onClick={() => isConnected && handleViewLive(cam.id)}
                      disabled={!isConnected}
                      style={{
                        width: "100%",
                        padding: "10px",
                        background: isConnected
                          ? "#3b82f6"
                          : darkMode
                            ? "#334155"
                            : "#e2e8f0",
                        border: "none",
                        borderRadius: "10px",
                        color: isConnected
                          ? "white"
                          : darkMode
                            ? "#64748b"
                            : "#94a3b8",
                        cursor: isConnected ? "pointer" : "not-allowed",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: "8px",
                        fontSize: "0.85rem",
                        fontWeight: 500,
                        transition: "background 0.2s ease",
                      }}
                      onMouseEnter={(e) => {
                        if (isConnected)
                          e.currentTarget.style.background = "#2563eb";
                      }}
                      onMouseLeave={(e) => {
                        if (isConnected)
                          e.currentTarget.style.background = "#3b82f6";
                      }}
                    >
                      {isConnected ? (
                        <>
                          <PlayCircleFilledIcon fontSize="small" />
                          Ver en vivo
                        </>
                      ) : (
                        <>
                          <VisibilityOffIcon fontSize="small" />
                          No disponible
                        </>
                      )}
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <style jsx>{`
        .camera-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 20px;
        }

        @media (max-width: 1200px) {
          .camera-grid {
            grid-template-columns: repeat(3, 1fr);
          }
        }

        @media (max-width: 900px) {
          .camera-grid {
            grid-template-columns: repeat(2, 1fr);
          }
        }

        @media (max-width: 500px) {
          .camera-grid {
            grid-template-columns: 1fr;
          }
        }

        .camera-card {
          animation: cardFadeIn 0.4s ease both;
        }

        .camera-card:nth-child(1) { animation-delay: 0.02s; }
        .camera-card:nth-child(2) { animation-delay: 0.04s; }
        .camera-card:nth-child(3) { animation-delay: 0.06s; }
        .camera-card:nth-child(4) { animation-delay: 0.08s; }
        .camera-card:nth-child(5) { animation-delay: 0.10s; }
        .camera-card:nth-child(6) { animation-delay: 0.12s; }
        .camera-card:nth-child(7) { animation-delay: 0.14s; }
        .camera-card:nth-child(8) { animation-delay: 0.16s; }

        @keyframes cardFadeIn {
          from {
            opacity: 0;
            transform: translateY(16px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
}

export default CameraList;
