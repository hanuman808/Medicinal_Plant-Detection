import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Clock, Trash2 } from "lucide-react";
import { getHistory, clearHistory } from "@/lib/historyStore";
import PlantResultCard from "@/components/PlantResultCard";
import { Button } from "@/components/ui/button";

export default function History() {
  const [history, setHistory] = useState<ReturnType<typeof getHistory>>([]);

  useEffect(() => {
    setHistory(getHistory());
  }, []);

  const handleClear = () => {
    clearHistory();
    setHistory([]);
  };

  return (
    <div className="min-h-screen pt-28 pb-16">
      <div className="container mx-auto px-6">
        <div className="flex items-center justify-between mb-10">
          <div>
            <h1 className="font-display text-3xl font-bold mb-1">Analysis History</h1>
            <p className="text-muted-foreground text-sm">Your previous plant identifications</p>
          </div>
          {history.length > 0 && (
            <Button variant="outline" size="sm" onClick={handleClear}>
              <Trash2 className="h-4 w-4 mr-2" /> Clear All
            </Button>
          )}
        </div>

        {history.length === 0 ? (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-20"
          >
            <Clock className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
            <p className="text-muted-foreground">No analyses yet. Upload a plant image to get started!</p>
          </motion.div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {history.map((item, i) => (
              <motion.div
                key={item.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.08 }}
              >
                <PlantResultCard result={item} />
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
