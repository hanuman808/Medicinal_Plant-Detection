import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { useNavigate, Link } from "react-router-dom";

export default function Login() {
  const { login, loading } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleLogin = async () => {
    setError("");

    // ✅ Validation
    if (!username || !password) {
      setError("Please enter username and password");
      return;
    }

    const res = await login(username, password);

    if (res.success) {
      navigate("/");
    } else {
      setError(res.message || "Login failed");
    }
  };

  return (
    <div className="flex h-screen items-center justify-center bg-gray-950 px-4">
      <div className="bg-gray-900 p-6 rounded-2xl w-full max-w-md shadow-xl">

        {/* Title */}
        <h2 className="text-green-400 text-2xl font-bold text-center mb-4">
          Welcome Back 🌿
        </h2>

        {/* Error */}
        {error && (
          <p className="text-red-400 text-sm mb-3 text-center">
            {error}
          </p>
        )}

        {/* Username */}
        <input
          className="w-full p-2 mb-3 bg-gray-800 rounded focus:ring-2 focus:ring-green-500 outline-none"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        {/* Password */}
        <input
          type="password"
          className="w-full p-2 mb-4 bg-gray-800 rounded focus:ring-2 focus:ring-green-500 outline-none"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        {/* Button */}
        <button
          onClick={handleLogin}
          disabled={loading}
          className="w-full bg-green-500 hover:bg-green-600 transition p-2 rounded font-medium disabled:opacity-50"
        >
          {loading ? "Logging in..." : "Login"}
        </button>

        {/* Register Link */}
        <p className="text-sm text-gray-400 mt-4 text-center">
          Don’t have an account?{" "}
          <Link
            to="/register"
            className="text-green-400 hover:underline"
          >
            Register
          </Link>
        </p>
      </div>
    </div>
  );
}