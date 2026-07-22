import axios from "axios";

export const apiUrl = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "");

const api = axios.create({
  baseURL: apiUrl || undefined,
  timeout: 30_000,
  headers: {
    "Content-Type": "application/json",
  },
});

export default api;
