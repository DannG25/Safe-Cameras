import api from "./client";

export const camerasApi = {
  list: () => api.get("/cam/cameras/").then((r) => r.data),

  detail: (pk) => api.get(`/cam/cameras/${pk}/`).then((r) => r.data),

  status: (pk) =>
    api.get(`/cam/cameras/${pk}/status/`).then((r) => r.data),

  poolStatus: () =>
    api.get("/cam/cameras/pool/status/").then((r) => r.data),

  connect: (pk) =>
    api.post(`/cam/cameras/${pk}/connect/`).then((r) => r.data),

  disconnect: (pk) =>
    api.post(`/cam/cameras/${pk}/disconnect/`).then((r) => r.data),

  shot: (pk) =>
    api
      .get(`/cam/cameras/${pk}/shot/`, { responseType: "blob" })
      .then((r) => r.data),

  record: (pk, duration = 10) =>
    api.post(`/cam/cameras/${pk}/record/`, { duration }).then((r) => r.data),

  streamUrl: (pk) =>
    `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/cam/cameras/${pk}/stream/`,

  snapshotUrl: (pk) =>
    `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/cam/cameras/${pk}/snapshot/`,
};
