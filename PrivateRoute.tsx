import React from "react";
import { Navigate } from "react-router-dom";

interface PrivateRouteProps {
  children: React.ReactNode; // ✅ تم تعديل JSX.Element إلى ReactNode
}

const PrivateRoute: React.FC<PrivateRouteProps> = ({ children }) => {
  const token = localStorage.getItem("token");

  if (!token) {
    // إذا ما فيه توكن → يحول للـ Login
    return <Navigate to="/" replace />;
  }

  return <>{children}</>; // ✅ نضمن عرض المحتوى بشكل صحيح
};

export default PrivateRoute;