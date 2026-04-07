import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Container,
  Typography,
  Button,
  Box,
  CircularProgress,
  Paper,
  Grid,
} from "@mui/material";
import { getUser, getCycleStatus } from "../api";

import { User, CycleStatus } from "../types";

// ✅ Recharts
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  BarChart,
  Bar,
  Legend,
} from "recharts";

const Dashboard = () => {
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<CycleStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchData = async () => {
      const token = localStorage.getItem("token");
      if (!token) {
        navigate("/");
        return;
      }

      try {
        const userResponse = await getUser();
        setUser(userResponse.data);

        try {
          const statusResponse = await getCycleStatus(1);
          setStatus(statusResponse.data);
        } catch {
          console.log("Cycle status endpoint غير متوفر");
        }
      } catch (error) {
        console.error(error);
        navigate("/");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/");
  };

  if (loading) {
    return (
      <Container sx={{ mt: 8, textAlign: "center" }}>
        <CircularProgress />
      </Container>
    );
  }

  // ✅ تحويل البيانات للرسم الجديد
  const contributionData =
    status?.monthly_data?.map((item: any) => ({
      month: `شهر ${item.month}`,
      paid: item.paid_count || 0,
      unpaid: item.unpaid_count || 0,
    })) || [];

  return (
    <Container maxWidth="md" sx={{ mt: 8 }}>
      <Typography variant="h4" gutterBottom>
        لوحة التحكم
      </Typography>

      {user && (
        <Paper sx={{ p: 2, mb: 3 }}>
          <Typography variant="h6">مرحباً، {user.name}!</Typography>
          <Typography>البريد: {user.email}</Typography>
          <Typography>
            رقم المجموعة: {user.group_id ?? "غير مرتبط"}
          </Typography>
        </Paper>
      )}

      {status && (
        <Paper sx={{ p: 2, mb: 3 }}>
          <Typography variant="h6">📊 حالة الجمعية</Typography>
          <Typography>📅 الشهر الحالي: {status.current_month}</Typography>
          <Typography>🏆 المستلم الحالي: {status.current_receiver}</Typography>
          <Typography>⏭️ القادم: {status.next_receiver}</Typography>

          {/* 🔵 الرسم القديم */}
          {status.monthly_data && (
            <Box mt={4} height={250}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={status.monthly_data}>
                  <CartesianGrid stroke="#eee" strokeDasharray="5 5" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="receiver_count"
                    stroke="#8884d8"
                  />
                </LineChart>
              </ResponsiveContainer>
            </Box>
          )}

          {/* 🔥 الرسم الجديد */}
          {contributionData.length > 0 && (
            <Box mt={5} height={300}>
              <Typography variant="h6" mb={2}>
                💰 حالة الدفع الشهري
              </Typography>

              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={contributionData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="paid" fill="#4caf50" />
                  <Bar dataKey="unpaid" fill="#f44336" />
                </BarChart>
              </ResponsiveContainer>
            </Box>
          )}
        </Paper>
      )}

      {/* ✅ هنا تم الإصلاح */}
      <Grid container spacing={2}>
        <Grid size={{ xs: 12, sm: 6 }}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6">📈 إحصائيات</Typography>
            <Typography>
              قريبًا: تحليل كامل للأداء المالي
            </Typography>
          </Paper>
        </Grid>

        <Grid size={{ xs: 12, sm: 6 }}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6">📝 المهام</Typography>
            <Typography>
              قريبًا: تنبيهات الدفع والمتأخرين
            </Typography>
          </Paper>
        </Grid>
      </Grid>

      <Button
        variant="contained"
        color="secondary"
        sx={{ mt: 4 }}
        onClick={handleLogout}
      >
        تسجيل الخروج
      </Button>
    </Container>
  );
};

export default Dashboard;