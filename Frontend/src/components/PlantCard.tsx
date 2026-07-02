export interface PlantData {
  name: string;
  image: string;
  description: string;
  scientificName?: string;
  family?: string;
  cycle?: string;
  watering?: string;
  uses?: string[];
}

export const searchPlant = async (
  plantName: string
): Promise<PlantData> => {
  try {
    const response = await fetch(
      `http://localhost:8000/plants/search?name=${encodeURIComponent(plantName)}`
    );

    if (!response.ok) {
      throw new Error("Plant not found");
    }

    const data = await response.json();

    console.log("Plant Data:", data);

    return {
      name: data.name || plantName,
      image: data.image || "/images/no-image.jpg",
      description: data.description || "No description available.",
      scientificName: data.scientific_name || "",
      family: data.family || "",
      cycle: data.cycle || "",
      watering: data.watering || "",
      uses: data.medicinalUses || []    };
  } catch (error) {
    console.error("Plant Search Error:", error);

    return {
      name: plantName,
      image: "/images/no-image.jpg",
      description: "No description available.",
      scientificName: "",
      family: "",
      cycle: "",
      watering: "",
      uses: []
    };
  }
};