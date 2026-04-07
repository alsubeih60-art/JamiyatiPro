// واجهات TypeScript للـDashboard
export interface User {
  id: number;
  name: string;
  email: string;
  group_id: number | null;
}

export interface CycleStatus {
  current_month: number;
  current_receiver: string;
  next_receiver: string;
  
  // بيانات شهرية للرسم البياني
  monthly_data?: {
    month: number;          // رقم الشهر
    receiver_count: number; // عدد المستلمين في الشهر
  }[];
}