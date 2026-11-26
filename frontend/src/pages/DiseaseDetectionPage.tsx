import React, { useRef, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileImage,
  Leaf,
  Loader2,
  ShieldAlert,
  UploadCloud,
} from "lucide-react";
import { DashboardLayout } from "../components/Layout";
import { diseaseApi, reportApi } from "../services/api";
import type { DiseasePrediction } from "../types";

export const DiseaseDetectionPage: React.FC = () => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<DiseasePrediction | null>(null);

  const handleFile = (file: File) => {
    setError("");
    setResult(null);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError("");
    try {
      const data = await diseaseApi.predict(selectedFile);
      setResult(data);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Prediction failed. Please try another image.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Plant Disease Detection</h1>
          <p className="text-sm text-slate-500 mt-1">
            Upload a clear leaf image for MobileNetV2 screening across 38 PlantVillage crop-disease classes.
          </p>
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          {/* Upload Card */}
          <div className="lg:col-span-5 agri-card p-6 space-y-5">
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={handleDrop}
              onClick={() => inputRef.current?.click()}
              className={`cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition ${
                dragging
                  ? "border-agri-600 bg-agri-50/70"
                  : "border-slate-200 hover:border-agri-500 hover:bg-slate-50/60"
              }`}
            >
              <input
                ref={inputRef}
                type="file"
                accept=".jpg,.jpeg,.png,.webp,.bmp"
                className="hidden"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  if (file) handleFile(file);
                }}
              />
              {previewUrl ? (
                <div className="space-y-3">
                  <img
                    src={previewUrl}
                    alt="Leaf preview"
                    className="mx-auto max-h-56 rounded-xl object-contain shadow-sm"
                  />
                  <p className="text-xs font-medium text-slate-600 flex items-center justify-center gap-1.5">
                    <FileImage className="h-3.5 w-3.5 text-agri-600" />
                    {selectedFile?.name}
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="mx-auto h-12 w-12 rounded-2xl bg-agri-50 text-agri-700 flex items-center justify-center">
                    <UploadCloud className="h-6 w-6" />
                  </div>
                  <p className="text-sm font-semibold text-slate-800">
                    Drag & drop leaf photo here, or click to browse
                  </p>
                  <p className="text-xs text-slate-400">Supports JPG, PNG, WEBP up to 10 MB</p>
                </div>
              )}
            </div>

            {error && (
              <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-sm text-rose-700">
                {error}
              </div>
            )}

            <button
              onClick={handleAnalyze}
              disabled={!selectedFile || loading}
              className="agri-btn-primary w-full py-3"
            >
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Running MobileNetV2 Inference...
                </>
              ) : (
                <>
                  <Leaf className="h-4 w-4" />
                  Analyze Leaf Health
                </>
              )}
            </button>
          </div>

          {/* Result Card */}
          <div className="lg:col-span-7 agri-card p-6">
            {!result && !loading && (
              <div className="h-full min-h-[320px] flex flex-col items-center justify-center text-center text-slate-400">
                <Leaf className="h-12 w-12 text-slate-300 mb-3" />
                <p className="font-medium text-slate-600">No prediction run yet</p>
                <p className="text-xs mt-1 max-w-sm">
                  Select a leaf image on the left and click &ldquo;Analyze Leaf Health&rdquo; to view detected plant,
                  disease, confidence score, and management recommendations.
                </p>
              </div>
            )}

            {loading && (
              <div className="h-full min-h-[320px] flex flex-col items-center justify-center text-center">
                <Loader2 className="h-10 w-10 animate-spin text-agri-700 mb-3" />
                <p className="font-semibold text-slate-800">Analyzing leaf texture and lesions...</p>
                <p className="text-xs text-slate-500 mt-1">Preprocessing 224×224 RGB tensor & running inference</p>
              </div>
            )}

            {result && !loading && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
                  <div>
                    <div className="flex items-center gap-2">
                      {result.is_healthy ? (
                        <span className="inline-flex items-center gap-1 rounded-full bg-agri-100 px-3 py-1 text-xs font-semibold text-agri-800">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Healthy
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 rounded-full bg-rose-100 px-3 py-1 text-xs font-semibold text-rose-800">
                          <ShieldAlert className="h-3.5 w-3.5" /> Diseased
                        </span>
                      )}
                      <span className="text-xs font-semibold text-slate-500">
                        Confidence: {(result.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <h2 className="text-xl font-bold text-slate-900 mt-2">
                      {result.plant_name} — {result.disease_name}
                    </h2>
                  </div>

                  <button
                    onClick={() => reportApi.downloadPdf("disease", result.id)}
                    className="agri-btn-secondary text-xs"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Export PDF
                  </button>
                </div>

                {result.is_uncertain && (
                  <div className="flex items-start gap-2.5 rounded-xl bg-amber-50 border border-amber-200 p-3.5 text-xs text-amber-900">
                    <AlertTriangle className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" />
                    <div>
                      <p className="font-semibold">Uncertain Prediction</p>
                      <p className="mt-0.5">
                        {result.uncertainty_reason ||
                          "Confidence is below 60%. The image may be outside supported PlantVillage classes or poorly lit."}
                      </p>
                    </div>
                  </div>
                )}

                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                    Top Model Candidates
                  </h3>
                  <div className="space-y-2">
                    {result.top_predictions.map((tp) => (
                      <div key={tp.raw_label} className="flex items-center gap-3 text-xs">
                        <span className="w-44 truncate font-medium text-slate-700">
                          {tp.plant_name} ({tp.disease_name})
                        </span>
                        <div className="flex-1 h-2 bg-slate-100 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-agri-600 rounded-full"
                            style={{ width: `${Math.round(tp.confidence * 100)}%` }}
                          />
                        </div>
                        <span className="w-12 text-right font-semibold text-slate-700">
                          {(tp.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="grid sm:grid-cols-3 gap-4 pt-2">
                  <div className="rounded-xl bg-slate-50 p-3.5">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Possible Symptoms</h4>
                    <ul className="space-y-1 text-xs text-slate-600 list-disc pl-4">
                      {result.symptoms.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3.5">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Management Practices</h4>
                    <ul className="space-y-1 text-xs text-slate-600 list-disc pl-4">
                      {result.management_practices.map((m, i) => (
                        <li key={i}>{m}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3.5">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Prevention Tips</h4>
                    <ul className="space-y-1 text-xs text-slate-600 list-disc pl-4">
                      {result.prevention_tips.map((p, i) => (
                        <li key={i}>{p}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <p className="text-[11px] text-slate-400 border-t border-slate-100 pt-3">
                  {result.disclaimer}
                </p>
              </motion.div>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};
