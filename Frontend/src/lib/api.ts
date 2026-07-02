import axios from "axios";

// ✅ Axios instance
const API = axios.create({
  baseURL: "http://localhost:8000",
});

// ✅ Attach token automatically
API.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ✅ ADD THIS LINE (VERY IMPORTANT)
export default API;

// ✅ Analyze function
export const analyzePlant = async (file: File) => {
  try {
    const formData = new FormData();
    formData.append("file", file);

    const response = await API.post("/predict", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    return {
      id: crypto.randomUUID(),
      plantName: response.data.plant_name,
      scientificName: response.data.scientific_name,
      confidence: response.data.confidence,
      medicinalUses: response.data.medicinal_uses || [],
      description: response.data.description,
      imageUrl: URL.createObjectURL(file),
      timestamp: new Date(),
    };
  } catch (error) {
    console.error("API Error:", error);
    throw new Error("Failed to analyze plant");
  }
};