// src/api/client.ts
import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL;
if (!baseURL) {
  throw new Error("VITE_API_BASE_URL must be defined in frontend/.env");
}

const api = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Auto-logout on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  },
);

// ── Auth ──────────────────────────────────────
export const register = (data: {
  email: string;
  full_name: string;
  password: string;
}) => api.post("/auth/register", data);

export const login = (email: string, password: string) => {
  // FastAPI OAuth2 expects form data not JSON
  const form = new FormData();
  form.append("email", email);
  form.append("password", password);
  return api.post("/auth/login", form);
};

export const getMe = () => api.get("/auth/me");

// ── CV ────────────────────────────────────────
export const uploadCV = (file: File) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/cv/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const analyzeCV = (job_description: string) =>
  api.post("/cv/analyze", { job_description });

export const deleteCV = () => api.delete("/cv/delete");
