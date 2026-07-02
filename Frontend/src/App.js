import React, { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);

  const handleUpload = async () => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch("http://127.0.0.1:8000/predict", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    setResult(data);
  };

  return (
    <div style={{ textAlign: "center", marginTop: "50px" }}>
      <h2>🌿 Plant Detection AI</h2>

      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <br /><br />

      <button onClick={handleUpload}>Predict</button>

      {result && (
        <div>
          <h3>Plant: {result.plant_name}</h3>
          <p>Confidence: {result.confidence}%</p>
          <p>{result.ai_info}</p>
        </div>
      )}
    </div>
  );
}

export default App;