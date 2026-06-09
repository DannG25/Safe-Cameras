import VideocamIcon from "@mui/icons-material/Videocam";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorOutlineIcon from "@mui/icons-material/ErrorOutline";
import FiberManualRecordIcon from "@mui/icons-material/FiberManualRecord";
import StatCard from "../ui/StatCard";
import { useCameraStats } from "../../hooks/useCameras";

function DashboardStats({ darkMode = true }) {
  const { data: stats } = useCameraStats();

  const cards = [
    { id: 1, label: "Total Cámaras", value: stats.total, icon: <VideocamIcon />, color: "#3b82f6" },
    { id: 2, label: "En Línea", value: stats.online, icon: <CheckCircleIcon />, color: "#22c55e" },
    { id: 3, label: "Desconectadas", value: stats.offline, icon: <ErrorOutlineIcon />, color: "#ef4444" },
    { id: 4, label: "En Grabación", value: stats.recording, icon: <FiberManualRecordIcon />, color: "#a855f7" },
  ];

  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
        gap: "20px",
        marginBottom: "40px",
      }}
    >
      {cards.map((card) => (
        <StatCard key={card.id} {...card} darkMode={darkMode} />
      ))}
    </div>
  );
}

export default DashboardStats;
