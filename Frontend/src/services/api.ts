// 📁 frontend/src/services/api.ts

export interface PlantResult {
  id: string;
  plantName: string;
  scientificName: string;
  confidence: number;
  medicinalUses: string[];
  description: string;
  imageUrl: string;
  timestamp: Date;
  /** "model" | "gemini_hybrid" — set when Gemini refines uncertain TF predictions */
  predictionSource?: string;
  /** Original TF softmax score (0–100) when hybrid was used */
  modelConfidence?: number;
  /** If open-world ID, closest name in your training set (hint only) */
  nearestDatasetClass?: string;
}

// ✅ Backend API base URL
const API_URL = "http://127.0.0.1:8000";

// ✅ Analyze plant (upload image → get AI result)
export async function analyzePlant(file: File): Promise<PlantResult> {
  try {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_URL}/predict`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error("Failed to analyze plant");
    }

    const data = await response.json();

    return {
  id: crypto.randomUUID(),
  plantName: data.plant_name,
  scientificName: data.scientific_name,
  confidence: data.confidence,
  medicinalUses: data.uses || [],   // ✅ FIX
  description: data.description,
  imageUrl: URL.createObjectURL(file),
  timestamp: new Date(),
  predictionSource: data.prediction_source,
  modelConfidence: data.model_confidence,
  nearestDatasetClass: data.nearest_dataset_class,
};
  } catch (error) {
    console.error("API Error:", error);
    throw error;
  }
}