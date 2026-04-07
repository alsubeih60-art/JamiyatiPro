import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Container,
  TextField,
  Button,
  Typography,
  Box,
  Alert,
} from "@mui/material";

const Register = () => {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [groupId, setGroupId] = useState<number | "">("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const navigate = useNavigate();

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    try {
      const response = await fetch("http://127.0.0.1:8000/users/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name,
          email,
          password,
          group_id: groupId === "" ? null : groupId,
        }),
      });

      const data = await response.json();

      if (response.ok) {
        setSuccess("تم تسجيل المستخدم بنجاح! يمكنك تسجيل الدخول الآن.");
        setTimeout(() => navigate("/"), 2000);
      } else {
        setError(data.detail || "حدث خطأ أثناء التسجيل");
      }
    } catch {
      setError("خطأ في الخادم، حاول مرة أخرى");
    }
  };

  return (
    <Container maxWidth="xs" sx={{ mt: 8 }}>
      <Typography variant="h4" component="h1" gutterBottom align="center">
        تسجيل مستخدم جديد
      </Typography>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {success && <Alert severity="success" sx={{ mb: 2 }}>{success}</Alert>}

      <Box component="form" onSubmit={handleRegister} noValidate>
        <TextField
          label="الاسم"
          fullWidth
          required
          margin="normal"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />

        <TextField
          label="البريد الإلكتروني"
          type="email"
          fullWidth
          required
          margin="normal"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <TextField
          label="كلمة المرور"
          type="password"
          fullWidth
          required
          margin="normal"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <TextField
          label="رقم المجموعة (اختياري)"
          type="number"
          fullWidth
          margin="normal"
          value={groupId}
          onChange={(e) =>
            setGroupId(e.target.value === "" ? "" : parseInt(e.target.value))
          }
        />

        <Button
          type="submit"
          variant="contained"
          color="primary"
          fullWidth
          sx={{ mt: 3 }}
        >
          تسجيل
        </Button>
      </Box>
    </Container>
  );
};

export default Register;