
import { useState } from "react";
import { motion } from "framer-motion";
import { Leaf, Sparkles, Shield, Zap, Search,X } from "lucide-react";
import heroImage from "@/assets/hero-plants.jpg";
import ImageUploader from "@/components/ImageUploader";
import PlantResultCard from "@/components/PlantResultCard";
import { PlantResult, analyzePlant } from "@/services/api";
import { addToHistory } from "@/lib/historyStore";
import { searchPlant, PlantData } from "@/components/PlantCard";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";
import { useToast } from "@/hooks/use-toast";
const features = [
  {
    icon: Sparkles,
    title: "AI-Powered",
    desc: "Advanced image recognition identifies plants in seconds",
  },
  {
    icon: Shield,
    title: "Trusted Data",
    desc: "Curated medicinal knowledge from scientific sources",
  },
  {
    icon: Zap,
    title: "Instant Results",
    desc: "Get identification, confidence scores, and usage info",
  },
];

export default function Index() {
  const [result, setResult] = useState<PlantResult | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // NEW SEARCH STATES
  const [searchQuery, setSearchQuery] = useState("");
  const [plantData, setPlantData] = useState<PlantData | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);

  const navigate = useNavigate();
  const { toast } = useToast();

  // EXISTING AI ANALYSIS FUNCTION
  const handleAnalyze = async (file: File) => {
    setIsAnalyzing(true);
    setResult(null);

    try {
      const res = await analyzePlant(file);
      setResult(res);
      addToHistory(res);
    } catch (err) {
      console.error(err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  // NEW SEARCH FUNCTION
const handlePlantSearch = async () => {
  // Check Login
  const token = localStorage.getItem("token");

  if (!token) {
    toast({
      title: "Login Required",
      description: "Please login to search medicinal plants.",
    });

    setTimeout(() => {
      navigate("/login");
    }, 1000);

    return;
  }

  if (!searchQuery.trim()) return;

  setSearchLoading(true);

  try {
    const data = await searchPlant(searchQuery);
    setPlantData(data);
  } catch (error) {
    console.error(error);
  } finally {
    setSearchLoading(false);
  }
};

  return (
    <div className="min-h-screen">
      {/* Hero */}
<section className="relative py-5 overflow-hidden">
          <img
          src={heroImage}
          alt="Medicinal plants in forest"
          className="absolute inset-0 w-full h-full object-cover opacity-30"
        />

        <div className="absolute inset-0 bg-gradient-to-b from-background/50 via-background/70 to-background" />

<div className="relative z-10 container mx-auto px-6 py-20">
          <div className="max-w-3xl mx-auto" >
            {/* SEARCH SECTION */}
            <motion.div
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.2 }}
              // className="max-w-3xl mx-auto mb-12"
            >
              <div className="flex gap-3">
                <input
                  type="text"
                  placeholder="Search medicinal plant by name (Neem, Tulsi, Aloe Vera...)"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      handlePlantSearch();
                    }
                    const clearSearchResult = () => {
  setPlantData(null);
  setSearchQuery("");
};
                  }}
                  className="flex-1 px-4 py-3 rounded-xl border border-border bg-card focus:outline-none focus:ring-2 focus:ring-primary"
                />

                <Button onClick={handlePlantSearch}>
                  <Search className="h-4 w-4 mr-2" />
                  Search
                </Button>
              </div>
            </motion.div>

            {/* SEARCH RESULT */}
            {searchLoading && (
              // <div className="max-w-2xl mx-auto mb-8">
                <div className="rounded-xl border border-border bg-card p-6">
                  Searching plant...
                </div>
              // </div>
            )}

         {plantData && !searchLoading && (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
  >
    <div className="relative rounded-2xl border border-border bg-card p-6 text-left">

      {/* Close Button */}
      <button
        onClick={() => {
          setPlantData(null);
          setSearchQuery("");
        }}
        className="absolute top-4 right-4 z-20 rounded-full bg-black/60 p-2 text-white hover:bg-red-500 transition"
      >
        <X className="h-5 w-5" />
      </button>

      <img
        src={plantData.image}
        alt={plantData.name}
        className="w-full h-72 object-cover rounded-xl mb-6"
      />

      <h2 className="text-3xl font-bold mb-2">
        {plantData.name}
      </h2>

      <p className="text-primary font-medium mb-4">
        {plantData.scientificName}
      </p>

      <p className="text-muted-foreground leading-relaxed">
        {plantData.description}
      </p>

      <h3 className="text-xl font-semibold mt-6 mb-3">
        Medicinal Uses
      </h3>

      <ul className="list-disc pl-6 space-y-2">
        {plantData.uses?.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>

    </div>
  </motion.div>
)}
            {/* EXISTING IMAGE UPLOADER */}
            <motion.div
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.3 }}
            >
              <ImageUploader
                onAnalyze={handleAnalyze}
                isAnalyzing={isAnalyzing}
              />
            </motion.div>
          </div>
        </div>
      </section>

      {/* EXISTING RESULT */}
  {result && (
  <section className="container mx-auto px-6 py-10">
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      // className="max-w-3xl mx-auto"
    >
      <PlantResultCard result={result} />
    </motion.div>
  </section>
)}

      {/* EXISTING FEATURES */}
<section className="container mx-auto px-6 pb-20">
          <h2 className="font-display text-3xl font-bold text-center mb-12">
          How It Works
        </h2>

        <div className="grid gap-6 md:grid-cols-3">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.15 }}
              className="rounded-xl p-6 bg-card border border-border"
            >
              <f.icon className="h-8 w-8 text-primary mb-4" />

              <h3 className="font-display text-lg font-semibold mb-2">
                {f.title}
              </h3>

              <p className="text-sm text-muted-foreground">
                {f.desc}
              </p>
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  );
}