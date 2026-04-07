import axios, { InternalAxiosRequestConfig } from "axios";

// إنشاء نسخة Axios مع قاعدة URL من متغير البيئة
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
});

// إعداد Interceptor للطلبات لإضافة التوكن
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// إعداد Interceptor للردود للتعامل مع حالة 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("token");
      window.location.href = "/";
    }
    return Promise.reject(error);
  }
);

// دوال API جاهزة للاستخدام
export const getUser = async () => {
  const res = await api.get("/users/me");
  return res.data;
};

export const getCycleStatus = async (cycleId: number) => {
  const res = await api.get(`/cycles/${cycleId}/status`);
  return res.data;
};

// التصدير الافتراضي للنسخة
export default api;