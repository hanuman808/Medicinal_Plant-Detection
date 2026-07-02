// import { useCallback, useState, useRef } from "react";
// import { Upload, Camera, X, Scan } from "lucide-react";
// import { motion, AnimatePresence } from "framer-motion";
// import { Button } from "@/components/ui/button";

// interface ImageUploaderProps {
//   onAnalyze: (file: File) => void; // ✅ FIXED TYPE
//   isAnalyzing: boolean;
// }

// export default function ImageUploader({ onAnalyze, isAnalyzing }: ImageUploaderProps) {
//   const [preview, setPreview] = useState<string | null>(null);
//   const [file, setFile] = useState<File | null>(null); // ✅ STORE FILE
//   const [dragOver, setDragOver] = useState(false);
//   const fileInputRef = useRef<HTMLInputElement>(null);

//   const handleFile = useCallback((file: File) => {
//     if (!file.type.startsWith("image/")) return;

//     setFile(file); // ✅ SAVE FILE

//     const reader = new FileReader();
//     reader.onload = (e) => setPreview(e.target?.result as string);
//     reader.readAsDataURL(file);
//   }, []);

//   const onDrop = useCallback(
//     (e: React.DragEvent) => {
//       e.preventDefault();
//       setDragOver(false);
//       const file = e.dataTransfer.files[0];
//       if (file) handleFile(file);
//     },
//     [handleFile]
//   );

//   const onFileChange = useCallback(
//     (e: React.ChangeEvent<HTMLInputElement>) => {
//       const file = e.target.files?.[0];
//       if (file) handleFile(file);
//     },
//     [handleFile]
//   );

//   return (
//     <div className="w-full max-w-xl mx-auto">
//       <AnimatePresence mode="wait">
//         {!preview ? (
//           <motion.div
//             key="upload"
//             initial={{ opacity: 0, y: 20 }}
//             animate={{ opacity: 1, y: 0 }}
//             exit={{ opacity: 0, y: -20 }}
//             onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
//             onDragLeave={() => setDragOver(false)}
//             onDrop={onDrop}
//             className={`relative rounded-2xl border-2 border-dashed p-12 text-center transition-all cursor-pointer ${
//               dragOver
//                 ? "border-primary bg-primary/5 glow-border"
//                 : "border-border hover:border-primary/50"
//             }`}
//             onClick={() => fileInputRef.current?.click()}
//           >
//             <input
//               ref={fileInputRef}
//               type="file"
//               accept="image/*"
//               className="hidden"
//               onChange={onFileChange}
//             />
//             <Upload className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
//             <p className="font-display text-lg font-semibold mb-1">
//               Drop your plant image here
//             </p>
//             <p className="text-sm text-muted-foreground mb-6">
//               or click to browse · supports JPG, PNG, WebP
//             </p>

//             <div className="flex justify-center gap-3">
//               <Button
//                 variant="outline"
//                 size="sm"
//                 onClick={(e) => {
//                   e.stopPropagation();
//                   fileInputRef.current?.click();
//                 }}
//               >
//                 <Upload className="h-4 w-4 mr-2" /> Browse
//               </Button>

//               <Button
//                 variant="outline"
//                 size="sm"
//                 onClick={(e) => {
//                   e.stopPropagation();
//                   fileInputRef.current?.click();
//                 }}
//               >
//                 <Camera className="h-4 w-4 mr-2" /> Camera
//               </Button>
//             </div>
//           </motion.div>
//         ) : (
//           <motion.div
//             key="preview"
//             initial={{ opacity: 0, scale: 0.95 }}
//             animate={{ opacity: 1, scale: 1 }}
//             exit={{ opacity: 0, scale: 0.95 }}
//             className="relative rounded-2xl overflow-hidden glow-border"
//           >
//             <img
//               src={preview}
//               alt="Plant preview"
//               className="w-full h-72 object-cover"
//             />

//             {isAnalyzing && (
//               <div className="absolute inset-0 bg-background/60 flex flex-col items-center justify-center">
//                 <div className="absolute inset-x-0 h-0.5 bg-primary/80 animate-scan-line" />
//                 <Scan className="h-10 w-10 text-primary animate-pulse mb-2" />
//                 <p className="text-sm font-medium text-primary">Analyzing plant…</p>
//               </div>
//             )}

//             {!isAnalyzing && (
//               <button
//                 onClick={() => {
//                   setPreview(null);
//                   setFile(null);
//                 }}
//                 className="absolute top-3 right-3 rounded-full bg-background/80 p-1.5"
//               >
//                 <X className="h-4 w-4" />
//               </button>
//             )}

//             {!isAnalyzing && (
//               <div className="p-4 bg-card">
//                 <Button
//                   className="w-full"
//                   onClick={() => file && onAnalyze(file)} // ✅ FIXED
//                 >
//                   <Scan className="h-4 w-4 mr-2" />
//                   Analyze Plant
//                 </Button>
//               </div>
//             )}
//           </motion.div>
//         )}
//       </AnimatePresence>
//     </div>
//   );
// }
import { useCallback, useState, useRef } from "react";
import { Upload, Camera, X, Scan } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";
import { useToast } from "@/hooks/use-toast";

interface ImageUploaderProps {
  onAnalyze: (file: File) => void;
  isAnalyzing: boolean;
}

export default function ImageUploader({
  onAnalyze,
  isAnalyzing,
}: ImageUploaderProps) {
  const [preview, setPreview] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();
  const { toast } = useToast();

  const handleFile = useCallback((file: File) => {
    if (!file.type.startsWith("image/")) return;

    setFile(file);

    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target?.result as string);
    reader.readAsDataURL(file);
  }, []);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);

      const droppedFile = e.dataTransfer.files[0];
      if (droppedFile) handleFile(droppedFile);
    },
    [handleFile]
  );

  const onFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const selectedFile = e.target.files?.[0];
      if (selectedFile) handleFile(selectedFile);
    },
    [handleFile]
  );

  const handleAnalyzeClick = () => {
    const token = localStorage.getItem("token");

    if (!token) {
      toast({
        title: "Login Required",
        description: "Please login to analyze plant images.",
      });

      setTimeout(() => {
        navigate("/login");
      }, 1000);

      return;
    }

    if (file) {
      onAnalyze(file);
    }
  };

  return (
<div className="w-full max-w-3xl p-10 mx-auto">
        <AnimatePresence mode="wait">
        {!preview ? (
          <motion.div
            key="upload"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={onDrop}
            className={`relative rounded-2xl border-2 border-dashed p-12 text-center transition-all cursor-pointer ${
              dragOver
                ? "border-primary bg-primary/5 glow-border"
                : "border-border hover:border-primary/50"
            }`}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={onFileChange}
            />

            <Upload className="mx-auto h-12 w-12 text-muted-foreground mb-4" />

            <p className="font-display text-lg font-semibold mb-1">
              Drop your plant image here
            </p>

            <p className="text-sm text-muted-foreground mb-6">
              or click to browse · supports JPG, PNG, WebP
            </p>

            <div className="flex justify-center gap-3">
              <Button
                variant="outline"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation();
                  fileInputRef.current?.click();
                }}
              >
                <Upload className="h-4 w-4 mr-2" />
                Browse
              </Button>

              <Button
                variant="outline"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation();
                  fileInputRef.current?.click();
                }}
              >
                {/* <Camera className="h-4 w-4 mr-2" /> */}
                {/* Camera */}

              </Button>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="preview"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="relative rounded-2xl overflow-hidden glow-border"
          >
            <img
              src={preview}
              alt="Plant preview"
              className="w-full h-72 object-cover"
            />

            {isAnalyzing && (
              <div className="absolute inset-0 bg-background/60 flex flex-col items-center justify-center">
                <div className="absolute inset-x-0 h-0.5 bg-primary/80 animate-scan-line" />

                <Scan className="h-10 w-10 text-primary animate-pulse mb-2" />

                <p className="text-sm font-medium text-primary">
                  Analyzing plant...
                </p>
              </div>
            )}

            {!isAnalyzing && (
              <button
                onClick={() => {
                  setPreview(null);
                  setFile(null);
                }}
                className="absolute top-3 right-3 rounded-full bg-background/80 p-1.5"
              >
                <X className="h-4 w-4" />
              </button>
            )}

            {!isAnalyzing && (
              <div className="p-4 bg-card">
                <Button
                  className="w-full"
                  onClick={handleAnalyzeClick}
                >
                  <Scan className="h-4 w-4 mr-2" />
                  Analyze Plant
                </Button>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}