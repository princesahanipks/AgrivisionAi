import axios from "axios";
import type {
  CropRecommendation,
  DashboardSummary,
  DiseasePrediction,
  SoilAnalysis,
  TokenResponse,
  User,
  WeatherData,
} from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";

export const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("agrivision_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authApi = {
  register: async (data: { email: string; full_name: string; password: string; location?: string }) => {
    const res = await api.post<TokenResponse>("/auth/register", data);
    return res.data;
  },
  login: async (data: { email: string; password: string }) => {
    const res = await api.post<TokenResponse>("/auth/login", data);
    return res.data;
  },
  me: async () => {
    const res = await api.get<User>("/auth/me");
    return res.data;
  },
  forgotPassword: async (email: string) => {
    const res = await api.post<{ message: string; email_configured: boolean }>("/auth/forgot-password", { email });
    return res.data;
  },
};

export const userApi = {
  getProfile: async () => (await api.get<User>("/users/profile")).data,
  updateProfile: async (data: Record<string, unknown>) => (await api.put<User>("/users/profile", data)).data,
  getDashboard: async () => (await api.get<DashboardSummary>("/users/dashboard")).data,
};

export const diseaseApi = {
  predict: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    const res = await api.post<DiseasePrediction>("/disease/predict", form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return res.data;
  },
  history: async (search?: string) => {
    const res = await api.get<DiseasePrediction[]>("/disease/history", {
      params: search ? { search } : undefined,
    });
    return res.data;
  },
  remove: async (id: number) => {
    await api.delete(`/disease/history/${id}`);
  },
};

export const cropApi = {
  recommend: async (payload: {
    nitrogen: number;
    phosphorus: number;
    potassium: number;
    temperature: number;
    humidity: number;
    ph: number;
    rainfall: number;
  }) => {
    const res = await api.post<CropRecommendation>("/crop/recommend", payload);
    return res.data;
  },
  history: async (search?: string) => {
    const res = await api.get<CropRecommendation[]>("/crop/history", {
      params: search ? { search } : undefined,
    });
    return res.data;
  },
  remove: async (id: number) => {
    await api.delete(`/crop/history/${id}`);
  },
};

export const soilApi = {
  analyze: async (payload: {
    nitrogen: number;
    phosphorus: number;
    potassium: number;
    ph: number;
    moisture?: number | null;
    soil_type?: string | null;
  }) => {
    const res = await api.post<SoilAnalysis>("/soil/analyze", payload);
    return res.data;
  },
  history: async (search?: string) => {
    const res = await api.get<SoilAnalysis[]>("/soil/history", {
      params: search ? { search } : undefined,
    });
    return res.data;
  },
  remove: async (id: number) => {
    await api.delete(`/soil/history/${id}`);
  },
};

export const weatherApi = {
  current: async (location: string) => {
    const res = await api.get<WeatherData>("/weather/current", { params: { location } });
    return res.data;
  },
};

export const reportApi = {
  downloadPdf: async (reportType: "disease" | "crop" | "soil", id: number) => {
    const res = await api.get(`/reports/${reportType}-${id}/pdf`, {
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `agrivision_${reportType}_report_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};
