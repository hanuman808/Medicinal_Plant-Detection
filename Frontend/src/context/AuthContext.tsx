import { createContext, useContext, useEffect, useState } from "react";
import API from "../lib/api";

const AuthContext = createContext<any>(null);

export const AuthProvider = ({ children }: any) => {
  const [user, setUser] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // ✅ Load user on refresh
  useEffect(() => {
    const storedUser = localStorage.getItem("username");
    if (storedUser) setUser(storedUser);
  }, []);

  // 🔐 LOGIN (FIXED ✅)
  const login = async (username: string, password: string) => {
    setLoading(true);

    try {
      console.log("LOGIN DATA:", { username, password }); // debug

      // ✅ SEND JSON (IMPORTANT FIX)
      const res = await API.post("/login", {
        username,
        password,
      });

      if (!res.data?.access_token) {
        throw new Error("Invalid response from server");
      }

      // ✅ Store token + user
      localStorage.setItem("token", res.data.access_token);
      localStorage.setItem("username", username);

      setUser(username);

      return { success: true };
    } catch (err: any) {
      console.log("ERROR:", err.response?.data);

      let msg = "Login failed";

      // ✅ Handle FastAPI errors properly
      if (Array.isArray(err.response?.data?.detail)) {
        msg = err.response.data.detail[0].msg;
      } else if (typeof err.response?.data?.detail === "string") {
        msg = err.response.data.detail;
      }

      return { success: false, message: msg };
    } finally {
      setLoading(false);
    }
  };

  // 📝 REGISTER (WORKING ✅)
  const register = async (data: {
    fullName: string;
    email: string;
    username: string;
    password: string;
  }) => {
    setLoading(true);

    try {
      await API.post("/register", data);

      // optional: auto-login after register
      localStorage.setItem("username", data.username);
      setUser(data.username);

      return { success: true };
    } catch (err: any) {
      let msg = "Registration failed";

      if (Array.isArray(err.response?.data?.detail)) {
        msg = err.response.data.detail[0].msg;
      } else if (typeof err.response?.data?.detail === "string") {
        msg = err.response.data.detail;
      }

      return { success: false, message: msg };
    } finally {
      setLoading(false);
    }
  };

  // 🚪 LOGOUT
  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    setUser(null);

    // optional redirect
    window.location.href = "/login";
  };

  return (
    <AuthContext.Provider
      value={{ user, login, register, logout, loading }}
    >
      {children}
    </AuthContext.Provider>
  );
};

// ✅ Hook
export const useAuth = () => useContext(AuthContext);