import api from "./client";

export const authApi = {
  login: (data) => api.post("/auth/login/", data).then((r) => r.data),

  register: (data) => api.post("/auth/register/", data).then((r) => r.data),

  refresh: (refreshToken) =>
    api.post("/auth/token/refresh/", { refresh: refreshToken }).then((r) => r.data),
};
