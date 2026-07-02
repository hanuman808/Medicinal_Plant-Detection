import { motion } from "framer-motion";
import { Leaf, Target, Heart } from "lucide-react";

export default function About() {
  return (
    <div className="min-h-screen pt-28 pb-16">
      <div className="container mx-auto px-6 max-w-3xl">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="font-display text-4xl font-bold mb-6">About HerbAI</h1>
          <p className="text-muted-foreground text-lg leading-relaxed mb-10">
            HerbAI combines advanced artificial intelligence with centuries of botanical and medicinal knowledge to help you identify and understand the healing properties of plants around you.
          </p>

          <div className="space-y-8">
            {[
              { icon: Target, title: "Our Mission", text: "To make medicinal plant knowledge accessible to everyone through cutting-edge AI technology, bridging the gap between traditional herbal wisdom and modern science." },
              { icon: Heart, title: "Why It Matters", text: "Over 80% of the world's population relies on traditional plant-based medicine. Understanding these plants can empower communities and promote sustainable health practices." },
              { icon: Leaf, title: "How It Works", text: "Upload a photo of any plant and our AI analyzes visual features — leaf shape, flower structure, color patterns — to identify the species and retrieve its known medicinal uses from our curated database." },
            ].map((s) => (
              <div key={s.title} className="flex gap-4 p-6 rounded-xl bg-card border border-border">
                <s.icon className="h-6 w-6 text-primary flex-shrink-0 mt-1" />
                <div>
                  <h3 className="font-display text-lg font-semibold mb-2">{s.title}</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">{s.text}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
