// src/types/plantResult.ts

export interface PlantResult {
  plantName: string;
  scientificName: string;
  imageUrl: string;
  confidence: number;
  medicinalUses: string[];
  description: string;
}