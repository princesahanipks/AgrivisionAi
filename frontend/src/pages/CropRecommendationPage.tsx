import React, { useState } from "react";
import { Download, Loader2, Sprout } from "lucide-react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { DashboardLayout } from "../components/Layout";
import { cropApi, reportApi } from "../services/api";
import type { CropRecommendation } from "../types";

export const CropRecommendationPage: React.FC = () => {
  const [form, setForm] = useState({
    nitrogen: "90",
    phosphorus: "42",
    potassium: "43",
    temperature: "21",
    humidity: "82",
    ph: "6.5",
    rainfall: "202",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<CropRecommendation | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await cropApi.recommend({
        nitrogen: Number(form.nitrogen),
        phosphorus: Number(form.phosphorus),
        potassium: Number(form.potassium),
        temperature: Number(form.temperature),
        humidity: Number(form.humidity),
        ph: Number(form.ph),
        rainfall: Number(form.rainfall),
      });
      setResult(data);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Could not generate crop recommendation.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Crop Recommendation System</h1>
          <p className="text-sm text-slate-500 mt-1">
            Powered by a Random Forest classifier trained on soil NPK, pH, and climate parameters.
          </p>
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          <form onSubmit={handleSubmit} className="lg:col-span-5 agri-card p-6 space-y-4">
            <h2 className="font-semibold text-slate-900">Measured Soil & Climate Inputs</h2>
            <div className="grid grid-cols-2 gap-3">
              {[
                { key: "nitrogen", label: "Nitrogen (N) kg/ha", min: 0, max: 300, step: "0.1" },
                { key: "phosphorus", label: "Phosphorus (P) kg/ha", min: 0, max: 300, step: "0.1" },
                { key: "potassium", label: "Potassium (K) kg/ha", min: 0, max: 300, step: "0.1" },
                { key: "ph", label: "Soil pH (0–14)", min: 0, max: 14, step: "0.1" },
                { key: "temperature", label: "Temperature (°C)", min: -10, max: 60, step: "0.1" },
                { key: "humidity", label: "Humidity (%)", min: 0, max: 100, step: "0.1" },
              ].map((f) => (
                <div key={f.key}>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">{f.label}</label>
                  <input
                    type="number"
                    required
                    min={f.min}
                    max={f.max}
                    step={f.step}
                    value={(form as any)[f.key]}
                    onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                    className="agri-input"
                  />
                </div>
              ))}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Rainfall (mm)</label>
              <input
                type="number"
                required
                min={0}
                max={1000}
                step="0.1"
                value={form.rainfall}
                onChange={(e) => setForm({ ...form, rainfall: e.target.value })}
                className="agri-input"
              />
            </div>

            {error && <div className="rounded-xl bg-rose-50 p-3 text-xs text-rose-700">{error}</div>}

            <button type="submit" disabled={loading} className="agri-btn-primary w-full py-3">
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" /> Evaluating Model...
                </>
              ) : (
                <>
                  <Sprout className="h-4 w-4" /> Get Crop Recommendation
                </>
              )}
            </button>
          </form>

          <div className="lg:col-span-7 agri-card p-6">
            {!result ? (
              <div className="h-full min-h-[300px] flex flex-col items-center justify-center text-center text-slate-400">
                <Sprout className="h-12 w-12 text-slate-300 mb-3" />
                <p className="font-medium text-slate-600">Enter your field parameters</p>
                <p className="text-xs mt-1 max-w-sm">
                  Submit measured NPK, pH, temperature, humidity, and rainfall to receive top crop recommendations.
                </p>
              </div>
            ) : (
              <div className="space-y-5">
                <div className="flex items-start justify-between border-b border-slate-100 pb-4">
                  <div>
                    <span className="text-xs font-semibold uppercase tracking-wider text-agri-700">
                      Top Recommended Crop
                    </span>
                    <h2 className="text-3xl font-extrabold text-slate-900 mt-1">{result.recommended_crop}</h2>
                    <p className="text-sm text-slate-500 mt-0.5">
                      Model Confidence: <strong>{(result.confidence * 100).toFixed(1)}%</strong>
                    </p>
                  </div>
                  <button
                    onClick={() => reportApi.downloadPdf("crop", result.id)}
                    className="agri-btn-secondary text-xs"
                  >
                    <Download className="h-3.5 w-3.5" /> Export PDF
                  </button>
                </div>

                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
                    Top 3 Crop Probabilities (%)
                  </h3>
                  <div className="h-44">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={result.top_crops.map((c) => ({
                          crop: c.crop,
                          confidence: Number((c.confidence * 100).toFixed(1)),
                        }))}
                      >
                        <XAxis dataKey="crop" tick={{ fontSize: 12 }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                        <Tooltip />
                        <Bar dataKey="confidence" fill="#16a34a" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="grid sm:grid-cols-2 gap-4">
                  <div className="rounded-xl bg-agri-50/70 p-4">
                    <h4 className="text-xs font-bold text-agri-900 mb-2">Suitable Environmental Conditions</h4>
                    <dl className="space-y-1 text-xs">
                      {Object.entries(result.suitable_conditions).map(([k, v]) => (
                        <div key={k} className="flex justify-between">
                          <dt className="capitalize text-slate-600">{k}</dt>
                          <dd className="font-semibold text-slate-900">{v}</dd>
                        </div>
                      ))}
                    </dl>
                  </div>

                  <div className="rounded-xl bg-slate-50 p-4">
                    <h4 className="text-xs font-bold text-slate-800 mb-2">Cultivation Guidance</h4>
                    <ul className="space-y-1.5 text-xs text-slate-600 list-disc pl-4">
                      {result.cultivation_guidance.map((g, i) => (
                        <li key={i}>{g}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <p className="text-[11px] text-slate-400 border-t border-slate-100 pt-3">{result.disclaimer}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
};
