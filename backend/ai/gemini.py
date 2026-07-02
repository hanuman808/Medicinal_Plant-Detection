# import { GoogleGenerativeAI } from "@google/generative-ai";

# // ⚠️ Direct API key (OK for testing only)
# const genAI = new GoogleGenerativeAI("YOUR_API_KEY");

# type PlantAIResponse = {
#   scientific_name: string;
#   medicinal_uses: string[];
#   description: string;
# };

# export const getPlantDetails = async (
#   plantName: string
# ): Promise<PlantAIResponse> => {
#   try {
#     const model = genAI.getGenerativeModel({
#       model: "gemini-1.5-flash",
#     });

#     const prompt = `
# Give details about the plant "${plantName}" in STRICT JSON format only.

# {
#   "scientific_name": "...",
#   "medicinal_uses": ["...", "..."],
#   "description": "..."
# }
# `;

#     const result = await model.generateContent(prompt);
#     const response = await result.response;
#     let text = response.text();

#     // ✅ Clean markdown if present
#     text = text.replace(/```json|```/g, "").trim();

#     try {
#       return JSON.parse(text);
#     } catch {
#       return {
#         scientific_name: plantName,
#         medicinal_uses: ["No structured data available"],
#         description: text,
#       };
#     }
#   } catch (error) {
#     console.error("Gemini API Error:", error);

#     return {
#       scientific_name: plantName,
#       medicinal_uses: ["Failed to fetch data"],
#       description: "AI service unavailable",
#     };
#   }
# };