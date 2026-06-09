export const MOCK_CAMERAS = [
  {
    id: 1,
    name: "Entrada Principal",
    type_camera: "bullet",
    ip_address: "192.168.1.100",
    location: "Entrada frontal",
    zone: "Perímetro",
    status: true,
    camera_model: { id: 1, name: "IP Exterior 4MP IR", brand: { name: "Hikvision" } },
    streaming_status: "connected",
  },
  {
    id: 2,
    name: "Patio Trasero",
    type_camera: "dome",
    ip_address: "192.168.1.101",
    location: "Patio posterior",
    zone: "Perímetro",
    status: true,
    camera_model: { id: 2, name: "Domo Interior 2K", brand: { name: "Dahua" } },
    streaming_status: "connected",
  },
  {
    id: 3,
    name: "Garaje Lateral",
    type_camera: "bullet",
    ip_address: "192.168.1.102",
    location: "Garaje",
    zone: "Perímetro",
    status: true,
    camera_model: { id: 3, name: "Bullet 5MP ColorVu", brand: { name: "Hikvision" } },
    streaming_status: "disconnected",
  },
  {
    id: 4,
    name: "Recepción Oficina",
    type_camera: "ptz",
    ip_address: "192.168.1.103",
    location: "Recepcion",
    zone: "Interior",
    status: true,
    camera_model: { id: 4, name: "PTZ 4K 25x Zoom", brand: { name: "Dahua" } },
    streaming_status: "connected",
  },
  {
    id: 5,
    name: "Callejón Posterior",
    type_camera: "ptz",
    ip_address: "192.168.1.104",
    location: "Callejón",
    zone: "Perímetro",
    status: true,
    camera_model: { id: 5, name: "PTZ 1080p Auto-track", brand: { name: "Axis" } },
    streaming_status: "recording",
  },
];

export const MOCK_POOL_STATUS = {
  pool: {
    1: { name: "Entrada Principal", ip: "192.168.1.100", location: "Entrada frontal", protocol: "rtsp", connected: true, error: "" },
    2: { name: "Patio Trasero", ip: "192.168.1.101", location: "Patio posterior", protocol: "rtsp", connected: true, error: "" },
    4: { name: "Recepción Oficina", ip: "192.168.1.103", location: "Recepción", protocol: "rtsp", connected: true, error: "" },
    5: { name: "Callejón Posterior", ip: "192.168.1.104", location: "Callejón", protocol: "rtsp", connected: true, error: "" },
  },
};

export const MOCK_STATS = {
  total: 24,
  online: 18,
  offline: 6,
  recording: 12,
};
