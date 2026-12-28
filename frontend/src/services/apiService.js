import axios from "axios";

// Diisi lewat file .env (lihat .env.example) — default ke backend lokal.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

/**
 * Memanggil POST /api/v1/detect/url pada backend FastAPI.
 * @param {string} url - URL yang akan dianalisis.
 * @returns {Promise<{url:string,status:string,threat_score:number,risk_level:'SAFE'|'SUSPICIOUS'|'HIGH',detected_features:string[],scan_timestamp:string}>}
 */
export async function scanUrl(url) {
  const { data } = await apiClient.post("/api/v1/detect/url", { url });
  return data;
}

export default apiClient;
