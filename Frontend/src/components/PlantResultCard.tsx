import { motion } from "framer-motion";
import { Sparkles, FlaskConical, BookOpen } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { PlantResult } from "./plantResult";
export default function PlantResultCard({ result }: { result: PlantResult }) {
  const confidenceColor =
    result.confidence >= 90
      ? "text-primary"
      : result.confidence >= 75
      ? "text-yellow-400"
      : "text-destructive";

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="rounded-2xl overflow-hidden glow-border bg-card"
      style={{ boxShadow: "var(--shadow-card)" }}
    >
      <div className="relative h-52">
        <img
          src={result.imageUrl}
          alt={result.plantName}
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-card via-transparent to-transparent" />
        <div className="absolute bottom-4 left-4 right-4">
          <h2 className="font-display text-2xl font-bold">{result.plantName}</h2>
          <p className="text-sm text-muted-foreground italic">{result.scientificName}</p>
        </div>
      </div>

      <div className="p-6 space-y-5">
        {/* Confidence */}
        <div className="flex items-center gap-3">
          <Sparkles className={`h-5 w-5 ${confidenceColor}`} />
          <div className="flex-1">
            <div className="flex justify-between text-sm mb-1">
              <span className="font-medium">Confidence</span>
              <span className={`font-bold ${confidenceColor}`}>
                {result.confidence.toFixed(1)}%
              </span>
            </div>
            <div className="h-2 rounded-full bg-muted overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${result.confidence}%` }}
                transition={{ duration: 1, ease: "easeOut" }}
                className="h-full rounded-full gradient-accent-bg"
              />
            </div>
          </div>
        </div>

        {/* Medicinal uses */}
        <div>
          <div className="flex items-center gap-2 mb-2">
            <FlaskConical className="h-4 w-4 text-primary" />
            <span className="text-sm font-semibold">Medicinal Uses</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {result.medicinalUses.map((use) => (
              <Badge key={use} variant="secondary" className="text-xs">
                {use}
              </Badge>
            ))}
          </div>
        </div>

        {/* Description */}
        <div>
          <div className="flex items-center gap-2 mb-2">
            <BookOpen className="h-4 w-4 text-primary" />
            <span className="text-sm font-semibold">Description</span>
          </div>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {result.description}
          </p>
        </div>
      </div>
    </motion.div>
  );
}
